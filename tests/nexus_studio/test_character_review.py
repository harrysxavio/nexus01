import hashlib
import json
import struct
import tempfile
import threading
import urllib.error
import urllib.request
import zlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
from app import LimitedThreadingHTTPServer, StudioApplication, owner_decision_required
from .test_portal import OWNER, write_fixture_package


def png_1x1():
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\x20\x40\x60\xff"))
            + chunk(b"IEND", b""))


class CharacterReviewHTTPIntegrationTests(unittest.TestCase):
    def test_owner_review_eligibility_excludes_qa_and_requires_candidate_state(self):
        actual = {"resource_type": "image", "status": "Candidato",
                  "label": "Tovan candidate atlas"}
        qa = {**actual, "label": "Tovan review sheet"}
        historical = {**actual, "status": "Histórico"}
        self.assertTrue(owner_decision_required(actual))
        self.assertFalse(owner_decision_required(qa))
        self.assertFalse(owner_decision_required(historical))

    def test_portal_owner_decisions_reconcile_only_exact_npc_masters(self):
        manifest = json.loads((ROOT / "design/npcs/rb05-a01-neutral-portraits-v001.json").read_text())
        masters = [a for a in manifest["assets"] if a.get("role") == "portrait_master_candidate"]
        self.assertEqual(len(masters), 2)
        for asset in masters:
            decision = asset["portal_owner_review"]
            self.assertEqual(decision["decision"], "approved")
            self.assertEqual(decision["scope"], "art")
            self.assertEqual(decision["artifact_sha256"], asset["sha256"])
            self.assertEqual(decision["artifact_revision"], "PR #59")
            self.assertIn("remain separate", decision["meaning"])
            self.assertIn("owner_art_approved", asset["approval"])
            self.assertTrue(asset["approval"].endswith("not_runtime"))
        exports = [a for a in manifest["assets"] if a.get("role") == "portrait_review_export"]
        self.assertTrue(exports)
        self.assertTrue(all(a["approval"] == "pending" for a in exports))
        self.assertEqual(manifest["review"]["state"], "OWNER_ART_APPROVED_RB05_SOURCE_IDENTITY_ACCEPTED_CANON_PENDING")

    def test_review_gallery_keeps_qa_sheets_out_of_character_asset_lists(self):
        manifest = json.loads((ROOT / "prototype/runemotion-m01/manifest-character-review-v001.json").read_text())
        refs = [asset for character in manifest["characters"] for asset in character["assets"]]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertNotIn("a01-portrait-comparison", refs)
        self.assertNotIn("a01-context-review", refs)
        self.assertNotIn("tovan-curiosity-board", refs)
        self.assertEqual(refs.count("tovan-pose-qa"), 1)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="nexus-character-review-")
        self.addCleanup(self.temp.cleanup)
        self.data = Path(self.temp.name)
        write_fixture_package(self.data)
        self.app = StudioApplication(self.data, base_path="/studio", allowed_users={OWNER})
        self.server = LimitedThreadingHTTPServer(("127.0.0.1", 0), self.app)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self._stop_server)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/studio"
        self.origin = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.character_manifest = self.data / "character-review.json"
        self.app.character_review_manifest_path = self.character_manifest
        self.action_manifest = self.data / "action-candidates.json"
        self.app.mvp_action_manifest_path = self.action_manifest
        self.app.drive_root.mkdir(parents=True, exist_ok=True)
        asset_path = self.app.drive_root / "design/review/approved-master.png"
        asset_path.parent.mkdir(parents=True, exist_ok=True)
        content = png_1x1()
        asset_path.write_bytes(content)
        manifest = {
            "schema": "rb11-character-review-sprite-first-v001",
            "characters": [{"key": "test", "name": "Test", "identity": "test",
                            "identity_state": "unconfirmed", "assets": ["master"]}],
            "assets": {"master": {"id": "rb11:portrait:test-master", "label": "test master",
                        "path": "design/review/approved-master.png", "sha256": hashlib.sha256(content).hexdigest(),
                        "bytes": len(content), "dimensions": [1, 1], "format": "PNG", "kind": "portrait_master",
                        "status": "approved_master", "source_pr": 1, "approval": "source_only"}}
        }
        self.character_manifest.write_text(json.dumps(manifest), encoding="utf-8")

    def _stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)

    def call(self, path, *, method="GET", body=None):
        headers = {"Tailscale-User-Login": OWNER, "Origin": self.origin}
        data = None if body is None else json.dumps(body).encode()
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(self.url + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                return response.status, response.read(), response.headers.get("Content-Type", ""), response.headers
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read(), exc.headers.get("Content-Type", ""), exc.headers

    def test_character_review_manifest_serves_only_pinned_asset_and_persists_notes(self):
        status, payload, _, _ = self.call("/api/v1/character-review/manifest")
        manifest = json.loads(payload)
        self.assertEqual(status, 200)
        self.assertTrue(manifest["assets"]["master"]["available"])
        asset_status, image, content_type, _ = self.call("/api/v1/game-assets/character-review-master")
        self.assertEqual((asset_status, content_type), (200, "image/png"))
        self.assertEqual(image, png_1x1())
        missing_status, _, _, _ = self.call("/api/v1/game-assets/character-review-unlisted")
        self.assertEqual(missing_status, 404)
        comment_status, _, _, _ = self.call("/api/v1/reviews", method="POST", body={
            "asset_id": "rb11:portrait:test-master", "kind": "comment", "value": "Revisión persistida"
        })
        self.assertEqual(comment_status, 201)
        review_status, review_payload, _, _ = self.call("/api/v1/reviews?asset_id=rb11%3Aportrait%3Atest-master")
        self.assertEqual(review_status, 200)
        self.assertEqual(json.loads(review_payload)["events"][0]["value"], "Revisión persistida")

    def test_character_review_projects_exact_owner_decision_and_correction(self):
        asset = json.loads(self.character_manifest.read_text())["assets"]["master"]
        with self.app.connect() as conn:
            conn.execute("""INSERT INTO review_decisions
                (asset_id,artifact_sha256,source_path,source,revision,decision,scope,justification,
                 evidence_reference,prior_decision_id,principal,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                (asset["id"],asset["sha256"],asset["path"],"drive","PR #1","approved","art",
                 "Exact fixture approval","NEXUS Studio",None,OWNER,"2026-12-12T10:00:00+00:00"))
        status, payload, _, _ = self.call("/api/v1/character-review/manifest")
        projected = json.loads(payload)["assets"]["master"]["owner_review"]
        self.assertEqual(status, 200)
        self.assertEqual(projected["state"], "approved")
        self.assertFalse(projected["correction_pending"])

        with self.app.connect() as conn:
            conn.execute("""INSERT INTO correction_requests
                (asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type,category)
                VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (asset["id"],"Exact correction","owner","2026-12-12T11:00:00+00:00",asset["sha256"],
                 asset["path"],"drive","PR #1","asset_correction","characters"))
        _, payload, _, _ = self.call("/api/v1/character-review/manifest")
        projected = json.loads(payload)["assets"]["master"]["owner_review"]
        self.assertEqual(projected["state"], "correction_requested")
        self.assertTrue(projected["correction_pending"])

        manifest = json.loads(self.character_manifest.read_text())
        manifest["assets"]["master"]["sha256"] = "1" * 64
        self.character_manifest.write_text(json.dumps(manifest), encoding="utf-8")
        _, payload, _, _ = self.call("/api/v1/character-review/manifest")
        projected = json.loads(payload)["assets"]["master"]["owner_review"]
        self.assertEqual(projected["state"], "pending")
        self.assertFalse(projected["correction_pending"])

    def test_character_review_hash_or_dimension_mismatch_is_not_served(self):
        data = json.loads(self.character_manifest.read_text())
        data["assets"]["master"]["sha256"] = "0" * 64
        self.character_manifest.write_text(json.dumps(data), encoding="utf-8")
        manifest = self.app.character_review_manifest()
        self.assertFalse(manifest["assets"]["master"]["available"])
        self.assertIsNone(self.app.character_review_asset_path("master"))

    def test_a01_manifest_pins_authored_passages_and_speaker_ids(self):
        # The service's asset catalog root can be an older checkout; the pinned runtime
        # narrative must come from the code checkout that contains this adapter.
        self.app.repo_root = self.data / "older-source-tree"
        manifest = self.app.a01_manifest()
        self.assertEqual(manifest["execution_contract_blob"], "609f38fea094d199a4eaf01ac69ac3c9fbc5c52b")
        self.assertEqual(manifest["speakers"]["RB05-005"], "Maela")
        self.assertEqual(manifest["speakers"]["RB05-006"], "Ivar")
        self.assertEqual(manifest["passages"]["s03a"]["lines"][2]["speaker"], "narrador")
        self.assertIn("Él asintió.", manifest["passages"]["s03a"]["lines"][2]["text"])

    def test_mvp_action_candidate_is_hash_pinned_and_served_from_private_output(self):
        relative = "mvp-assets/tovan-actions-v001/evade.png"
        target = self.data / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        content = png_1x1()
        target.write_bytes(content)
        asset_id = "tovanEvadeAction"
        self.action_manifest.write_text(json.dumps({
            "schema": "rb11-mvp-a20-action-candidates-v001",
            "assets": {asset_id: {"path": relative, "sha256": hashlib.sha256(content).hexdigest(),
                                   "bytes": len(content), "dimensions": [1, 1]}},
            "actions": {"evade": {"asset": asset_id, "sequence": [0, 1, 2, 1, 0],
                                    "frame_durations_ms": [80, 120, 180, 160, 180],
                                    "status": "candidate_pending_RB08_and_owner_perceptual_review"}}
        }), encoding="utf-8")
        status, payload, _, _ = self.call("/api/v1/mvp/manifest")
        manifest = json.loads(payload)
        self.assertEqual(status, 200)
        self.assertTrue(manifest["action_candidates"]["assets"][asset_id]["available"])
        self.assertEqual(manifest["action_candidates"]["actions"]["evade"]["sequence"], [0, 1, 2, 1, 0])
        asset_status, image, content_type, _ = self.call(f"/api/v1/game-assets/{asset_id}")
        self.assertEqual((asset_status, content_type, image), (200, "image/png", content))


if __name__ == "__main__":
    unittest.main()
