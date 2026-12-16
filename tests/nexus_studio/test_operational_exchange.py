from __future__ import annotations

import json
import fcntl
import hashlib
import sqlite3
import tempfile
import unittest
import base64
from types import SimpleNamespace
from pathlib import Path

from .test_portal import OWNER, write_fixture_package
from app import StudioApplication
from operational_exchange import _catalog_receipts, OperationalExchange, operational_error_summary, safe_text


class FakeGitHubExchange(OperationalExchange):
    def __init__(self, app):
        super().__init__(app)
        self.remote_issues = []
        self.remote_comments = {}
        self.state_digest = None
        self.published = []
        self.blobs = {}

    def _gh(self, args, payload=None):
        route = args[-1]
        if route.endswith("/contents/operational/receipts?ref=studio-state"):
            return [{"type": "file", "path": path, "sha": hashlib.sha1(
                f"blob {len(body)}\0".encode() + body, usedforsecurity=False).hexdigest()}
                for path, body in self.blobs.items()]
        if route.startswith(f"repos/{self.repo}/issues?"):
            return list(self.remote_issues)
        if route == f"repos/{self.repo}/issues":
            issue = {"number": len(self.remote_issues) + 101, "html_url": "https://github.com/harrysxavio/nexus01/issues/101",
                     "title": payload["title"], "body": payload["body"], "state": "open"}
            self.remote_issues.append(issue)
            return issue
        if "/comments" in route and payload:
            number = int(route.split("/issues/")[1].split("/")[0])
            self.remote_comments.setdefault(number, []).append({"id": len(self.remote_comments.get(number, [])) + 1,
                                                                 "body": payload.get("body", "")})
            return {"id": len(self.remote_comments[number])}
        if "/comments?per_page=" in route:
            return self.remote_comments.get(int(route.split("/issues/")[1].split("/")[0]), [])
        raise AssertionError(f"Unexpected GitHub API call: {args}")

    def _reopen_unapproved_issues(self, issues):
        return

    def _publish_file(self, body: bytes, digest: str) -> str:
        self.state_digest = digest
        self.published.append(json.loads(body))
        return "a" * 40

    def _publish_blob(self, path: str, body: bytes, digest: str) -> str:
        self.assert_blob_digest(path, body, digest)
        self.blobs[path] = body
        if path == "operational/studio-state.json":
            return self._publish_file(body, digest)
        return "b" * 40

    @staticmethod
    def assert_blob_digest(path, body, digest):
        import hashlib
        if hashlib.sha256(body).hexdigest() != digest or digest not in path:
            raise AssertionError("content-addressed receipt shard path/hash mismatch")


class OperationalExchangeTests(unittest.TestCase):
    def test_publisher_error_is_safe_and_never_exposes_traceback(self):
        raw = "RuntimeError: pthread_create failed; /home/harrys/private/token=secret-value"
        self.assertIn("límite temporal", operational_error_summary(raw))
        self.assertNotIn("secret-value", operational_error_summary(raw))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="nexus-ops-exchange-")
        self.data = Path(self.temp.name)
        write_fixture_package(self.data)
        self.app = StudioApplication(self.data, base_path="/studio", allowed_users={OWNER})
        self.exchange = FakeGitHubExchange(self.app)

    def tearDown(self):
        self.temp.cleanup()

    def test_general_correction_issue_routes_to_discipline_by_observed_defect(self):
        samples = [
            ({"request_type": "general", "category": "gameplay", "value": "G01 queda detrás del cuerpo"}, "RB04", ["RB06"]),
            ({"request_type": "general", "category": "gameplay", "value": "La acción observar inicia un ataque"}, "RB06", ["RB07"]),
            ({"request_type": "general", "category": "gameplay", "value": "Tovan camina sin cambiar de pose"}, "RB08", ["RB01"]),
        ]
        for request, expected_primary, expected_support in samples:
            with self.subTest(request=request["value"]):
                self.assertEqual(self.exchange._discipline(request), (expected_primary, expected_support))

    def test_exact_projected_closure_must_cover_every_issue_member(self):
        from unittest.mock import patch
        exchange = OperationalExchange(self.app)
        exchange._remember_issue("group", [{"id": 8}, {"id": 9}],
                                 {"number": 102, "html_url": "https://github.com/harrysxavio/nexus01/issues/102",
                                  "state": "closed", "title": "group"})
        rows = [{"id": 8, "state": "closed_by_approval"}]
        with patch("review_center.correction_workboard", return_value={"requests": rows}), patch.object(exchange, "_gh") as gh:
            exchange._reopen_unapproved_issues([{"number": 102, "state": "closed"}])
            gh.assert_called_once()
            gh.reset_mock()
            rows.append({"id": 9, "state": "closed_by_approval"})
            exchange._reopen_unapproved_issues([{"number": 102, "state": "closed"}])
            gh.assert_not_called()

    def test_sync_defers_publication_and_pending_event_marks_status_stale(self):
        self.assertEqual(self.exchange.run_once()["state"], "published")
        self.assertFalse(self.exchange.status()["stale"])
        self.app.queue_operational_publication("test:pending", "catalog_sync")
        with (self.data / "studio-worker.lock").open("a+") as worker:
            fcntl.flock(worker, fcntl.LOCK_EX)
            self.assertEqual(self.exchange.run_once()["state"], "running")
            self.assertTrue(self.exchange.status()["stale"])
            self.assertEqual(self.exchange.status()["pending_events"], 1)
        self.assertEqual(self.exchange.run_once()["state"], "published")

    def test_remote_shards_must_match_git_blob_identity(self):
        self.exchange.run_once()
        path, body = next(iter(self.exchange.blobs.items()))
        self.exchange.blobs[path] = b"invalid"
        self.exchange.run_once()
        self.assertEqual(self.exchange.blobs[path], body)
        self.exchange._publish_blob = lambda *args: self.fail("Re-uploaded an unchanged receipt")
        self.assertEqual(self.exchange.run_once()["state"], "published")

    def test_fresh_catalog_supersedes_old_receipt_and_remote_inventory(self):
        catalog = self.app.catalog()
        catalog.update(schema="nexus-studio-catalog-v1", summary={"github_commit": "a", "generated_at": "now"})
        item = catalog["assets"][0]
        item.update(source="drive", source_path="design/current.png", version="v002")
        (self.app.state_dir / "resource-receipts.json").write_text(json.dumps([
            {"catalog_asset_id": item["id"], "computed_sha256": "old", "version": "v001",
             "manifest_hash_match": True, "receipt_status": "RECEIVED_HASH_VERIFIED"}]))
        inventory = {**catalog["summary"], "files": {item["source_path"]: {
            "bytes": item["bytes"], "md5": "a" * 32, "verified": True}}}
        (self.app.state_dir / "drive-verification.json").write_text(json.dumps(inventory))
        rows = _catalog_receipts(self.app)
        self.assertEqual(len(rows), len(catalog["assets"]))
        self.assertEqual(rows[0]["version"], "v002")
        self.assertTrue(rows[0]["drive_bytes_md5_match"])
        self.assertNotIn("manifest_hash_match", rows[0])
        catalog["summary"]["generated_at"] = "later"
        self.assertEqual(_catalog_receipts(self.app)[0]["receipt_status"], "NOT_VERIFIED")

    def test_owner_events_are_transactionally_queued(self):
        asset = self.app.assets()[0]
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "revisar dibujo", OWNER, "2026-12-12T00:00:00Z", asset["sha256"], "design/test.png", "github", "v001", "asset_correction"))
            conn.execute("INSERT INTO review_decisions(asset_id,artifact_sha256,source_path,source,revision,decision,scope,justification,evidence_reference,principal,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                         (asset["id"], asset["sha256"], "design/test.png", "github", "v001", "approved", "art", "bien resuelto", "Studio", OWNER, "2026-12-12T00:01:00Z"))
            conn.execute("INSERT INTO review_events(asset_id,kind,value,principal,created_at,artifact_sha256,source_path,source,revision) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "comment", "más contraste", OWNER, "2026-12-12T00:02:00Z", asset["sha256"], "design/test.png", "github", "v001"))
        with self.app.connect() as conn:
            events = [tuple(row) for row in conn.execute("SELECT event_key,event_type FROM operational_outbox ORDER BY id")]
        self.assertEqual(events, [("request:1", "correction_request"), ("decision:1", "owner_decision"),
                                  ("review:1", "owner_observation")])

    def test_projection_redacts_personal_fields_and_secrets(self):
        self.assertEqual(safe_text("email harry@example.com token=abc123456789012345678901 session 12345678-1234-1234-1234-123456789012"),
                         "email [correo omitido] [secreto omitido] session [id de sesión omitido]")
        self.assertEqual(safe_text("evidence /home/harrys/nexus/private.png"),
                         "evidence [ruta privada omitida]")
        asset = self.app.assets()[0]
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "correo someone@example.com; ghp_abcdefghijklmnopqrstuvwxyz123456", OWNER,
                          "2026-12-12T00:00:00Z", asset["sha256"], "design/test.png", "github", "v001", "asset_correction"))
            conn.execute("INSERT INTO review_events(asset_id,kind,value,principal,created_at) VALUES(?,?,?,?,?)",
                         ("test-fixture", "comment", "RB11 browser persistence verification.", OWNER,
                          "2026-12-12T00:00:01Z"))
        self.exchange.remote_issues = []
        self.exchange.run_once()
        payload = json.dumps(self.exchange.published[-1])
        self.assertNotIn("someone@example.com", payload)
        self.assertNotIn("ghp_abcdefghijklmnopqrstuvwxyz123456", payload)
        self.assertNotIn(OWNER, payload)
        self.assertIn("[correo omitido]", payload)
        self.assertEqual(self.exchange.published[-1]["owner_observations"], [])

    def test_receipts_are_sharded_and_indexed_before_state_publication(self):
        self.exchange.run_once()
        state = self.exchange.published[-1]
        receipt_index = state["catalog_receipt_manifest"]
        self.assertEqual(receipt_index["schema"], "nexus-studio-receipt-shards-v001")
        self.assertGreater(receipt_index["records"], 0)
        self.assertTrue(receipt_index["shards"])
        for shard in receipt_index["shards"]:
            body = self.exchange.blobs[shard["path"]]
            self.assertLess(len(body), 1024 * 1024)
            self.assertEqual(len(json.loads(body)), shard["records"])

    def test_issue_creation_and_projection_retries_are_idempotent(self):
        asset = self.app.assets()[0]
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "detalle inicial", OWNER, "2026-12-12T00:00:00Z", asset["sha256"], "design/characters/test.png", "github", "v001", "asset_correction"))
        first = self.exchange.run_once()
        self.assertEqual(first["state"], "published")
        self.assertEqual(len(self.exchange.remote_issues), 1)
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "detalle inicial", OWNER, "2026-12-12T00:01:00Z", asset["sha256"], "design/characters/test.png", "github", "v001", "asset_correction"))
        self.exchange.run_once(force=True)
        self.assertEqual(len(self.exchange.remote_issues), 1)
        self.assertIn("NEXUS-CORRECTION:", self.exchange.remote_issues[0]["body"])
        self.assertEqual(len(self.exchange.remote_comments[101]), 1)
        self.assertEqual(self.exchange.published[-1]["correction_issues"][0]["correction_ids"], [1, 2])
        self.exchange.run_once(force=True)
        self.assertEqual(len(self.exchange.remote_issues), 1)
        self.assertEqual(self.exchange.published[-1]["owner_decisions"], [])
        with self.app.connect() as conn:
            before_restart_ids = json.loads(conn.execute(
                "SELECT correction_ids FROM operational_issue_links").fetchone()[0])
        self.assertEqual(before_restart_ids, [1, 2])
        restarted_app = StudioApplication(self.data, base_path="/studio", allowed_users={OWNER})
        restarted = FakeGitHubExchange(restarted_app)
        restarted.remote_issues = list(self.exchange.remote_issues)
        restarted.remote_comments = dict(self.exchange.remote_comments)
        restarted.run_once()
        self.assertEqual(len(restarted.remote_issues), 1)
        with restarted_app.connect() as conn:
            linked_ids = json.loads(conn.execute(
                "SELECT correction_ids FROM operational_issue_links").fetchone()[0])
        self.assertEqual(linked_ids, [1, 2])

    def test_duplicate_ivar_observations_are_consolidated_with_all_original_comments(self):
        rows = [
            (10, "veo ambas caras iguales, no entiendo que deberia ver aquí, si es cambio de expresión debería notarse mas"),
            (11, "verificar, no veo cambios en la expresion"),
            (12, "por favor esta es la 3ra vez que pido que revisen este recurso, no tiene cambio en la expresión, evaluar y cambiar"),
            (14, "dar mas expresión a su cara de reconocimiento"),
        ]
        with self.app.connect() as conn:
            for identifier, comment in rows:
                conn.execute("""INSERT INTO correction_requests
                    (id,asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type,category)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                    (identifier, "asset-ivar", comment, OWNER, f"2026-12-12T00:{identifier:02d}:00Z",
                     "e" * 64, "design/npcs/a01/ivar-portrait-reconocimiento-v001-master.png",
                     "drive", "v001", "asset_correction", "Recurso gráfico"))
        self.exchange.run_once()
        self.assertEqual(len(self.exchange.remote_issues), 1)
        with self.app.connect() as conn:
            link = dict(conn.execute("SELECT * FROM operational_issue_links").fetchone())
        self.assertEqual(json.loads(link["correction_ids"]), [10, 11, 12, 14])
        issue_body = self.exchange.remote_issues[0]["body"]
        for identifier, comment in rows:
            self.assertIn(f"Solicitud #{identifier}", issue_body)
            self.assertIn(comment, issue_body)

    def test_new_outbox_event_retries_immediately_after_failure(self):
        original = self.exchange._repo_issues
        attempts = {"count": 0}
        def fail_once():
            attempts["count"] += 1
            if attempts["count"] == 1:
                raise RuntimeError("simulated connection failure")
            return original()
        self.exchange._repo_issues = fail_once
        asset = self.app.assets()[0]
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "detalle inicial", OWNER, "2026-12-12T00:00:00Z", asset["sha256"], "design/characters/test.png", "github", "v001", "asset_correction"))
        failed = self.exchange.run_once()
        self.assertEqual(failed["state"], "failed")
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "otro detalle", OWNER, "2026-12-12T00:01:00Z", asset["sha256"], "design/characters/test.png", "github", "v001", "asset_correction"))
        retried = self.exchange.run_once()
        self.assertEqual(retried["state"], "published")
        self.assertEqual(attempts["count"], 3)  # una llamada fallida y dos lecturas de reconciliación al publicar

    def test_explicit_specialist_receipt_imports_once(self):
        asset = self.app.assets()[0]
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "detalle inicial", OWNER, "2026-12-12T00:00:00Z", asset["sha256"], "design/prototype/test.png", "github", "v001", "asset_correction"))
        self.exchange.run_once()
        self.exchange.remote_comments[101] = [{"id": 9001, "user": {"login": "rb11-agent"},
            "body": "NEXUS-STATUS: assigned\nNEXUS-RESPONSIBLE: RB11\nRecibí la corrección y revisaré el maestro."}]
        self.exchange.run_once(force=True)
        self.exchange.run_once(force=True)
        with self.app.connect() as conn:
            events = [dict(row) for row in conn.execute("SELECT * FROM correction_status_events")]
            imported = conn.execute("SELECT COUNT(*) FROM operational_imported_comments WHERE comment_id=9001").fetchone()[0]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["state"], "assigned")
        self.assertEqual(events[0]["responsible"], "RB11")
        self.assertEqual(events[0]["principal"], "github:rb11-agent")
        self.assertEqual(imported, 1)

    def test_verified_custodian_can_report_in_progress_without_synthetic_assignment(self):
        asset = self.app.assets()[0]
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type) VALUES(?,?,?,?,?,?,?,?,?)",
                         (asset["id"], "halo de borde", OWNER, "2026-12-12T00:00:00Z", asset["sha256"],
                          "design/characters/tovan/walk-v014.gif", "github", "v014", "asset_correction"))
        self.exchange.run_once()
        self.exchange.remote_comments[101] = [{"id": 9002, "user": {"login": "harrysxavio"},
            "body": "NEXUS-STATUS: in_progress\nNEXUS-RESPONSIBLE: RB08\nRecibo exacto y corrección en curso."}]
        # Simulate the old importer state: comment cursor advanced although the
        # transition was rejected before an event reached the ledger.
        with self.app.connect() as conn:
            conn.execute("INSERT INTO operational_imported_comments(comment_id,issue_number,imported_at) VALUES(?,?,?)",
                         (9002, 101, "2026-12-12T00:01:00Z"))
        self.exchange.run_once(force=True)
        self.exchange.run_once(force=True)
        with self.app.connect() as conn:
            events = [dict(row) for row in conn.execute("SELECT * FROM correction_status_events")]
            imported = conn.execute("SELECT COUNT(*) FROM operational_imported_comments WHERE comment_id=9002").fetchone()[0]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["state"], "in_progress")
        self.assertEqual(events[0]["responsible"], "RB08")
        self.assertEqual(imported, 1)

    def test_state_branch_update_is_idempotent_and_keeps_auth_out_of_arguments(self):
        class Runner:
            def __init__(self):
                self.raw = None
                self.puts = 0
                self.commands = []
                self.envs = []

            def __call__(self, command, **kwargs):
                self.commands.append(command)
                self.envs.append(kwargs.get("env", {}))
                route = next((arg for arg in command if arg.startswith("repos/")), command[-1])
                if route.endswith("git/ref/heads/studio-state"):
                    return SimpleNamespace(returncode=0, stdout='{"ref":"refs/heads/studio-state"}', stderr="")
                if route.endswith("contents/operational/studio-state.json?ref=studio-state"):
                    if self.raw is None:
                        return SimpleNamespace(returncode=1, stdout="", stderr="HTTP 404 Not Found")
                    content = base64.b64encode(self.raw).decode()
                    return SimpleNamespace(returncode=0, stdout=json.dumps({"content":content,"commit":{"sha":"b"*40}}), stderr="")
                if route.endswith("contents/operational/studio-state.json") and "--method" in command:
                    data=json.loads(kwargs["input"]);self.raw=base64.b64decode(data["content"]);self.puts+=1
                    return SimpleNamespace(returncode=0, stdout=json.dumps({"commit":{"sha":"b"*40}}), stderr="")
                raise AssertionError(command)

        runner=Runner();exchange=OperationalExchange(self.app,runner=runner)
        payload=b'{"schema":"test"}\n';digest=__import__("hashlib").sha256(payload).hexdigest()
        first=exchange._publish_file(payload,digest);second=exchange._publish_file(payload,digest)
        self.assertEqual(first,"b"*40);self.assertEqual(second,"b"*40);self.assertEqual(runner.puts,1)
        self.assertTrue(all(env.get("GOMAXPROCS") == "1" for env in runner.envs))
        self.assertFalse(any("--header" in command for command in runner.commands))
        self.assertTrue(all("ghp_" not in " ".join(command) for command in runner.commands))


if __name__ == "__main__":
    unittest.main()
