from __future__ import annotations

import hashlib
import json
import struct
import tempfile
import threading
import sqlite3
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch
from pathlib import Path

from .test_portal import OWNER, write_fixture_package
from app import LimitedThreadingHTTPServer, StudioApplication, StudioRequestHandler
from review_center import _make_delivery, _review_artifact, _suggest_general_owner, _visual_lock, review_center_data


class ReviewCenterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="nexus-review-center-test-")
        self.data = Path(self.temp.name)
        self.assets, self.package = write_fixture_package(self.data)
        self.app = StudioApplication(self.data, base_path="/studio", allowed_users={OWNER})
        self.server = LimitedThreadingHTTPServer(("127.0.0.1", 0), self.app)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/studio"
        self.origin = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.temp.cleanup()

    def call(self, path, *, method="GET", body=None, identity=OWNER, origin=True):
        headers = {}
        if identity is not None:
            headers["Tailscale-User-Login"] = identity
        if origin:
            headers["Origin"] = self.origin
        data = None if body is None else json.dumps(body).encode()
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(self.url + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                return response.status, response.read(), response.headers.get("Content-Type", ""), response.headers
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read(), exc.headers.get("Content-Type", ""), exc.headers

    def test_center_api_and_owner_request_flow_use_existing_database(self):
        status, raw, _, _ = self.call("/api/v1/review-center")
        self.assertEqual(status, 200)
        data = json.loads(raw)
        self.assertIn("corrections", data)
        self.assertIn("deliveries", data)
        counts = data["counts"]
        self.assertEqual(counts["deliveries"], counts["deliveries_available"] + counts["deliveries_pending_receipt"])
        self.assertEqual(counts["deliveries"], counts["deliveries_complete_receipt"] + counts["deliveries_incomplete_receipt"])
        self.assertEqual(counts["delivery_artifacts_total"],
                         counts["delivery_artifacts_available"] + counts["delivery_artifacts_missing"])
        self.assertEqual(counts["deliveries_available"], counts["deliveries_complete_receipt"])
        self.assertEqual(counts["deliveries_pending_receipt"], counts["deliveries_incomplete_receipt"])
        self.assertIn("deliveries_exact_duplicates_suppressed", counts)
        self.assertIn("history", data)
        status, raw, _, _ = self.call("/api/v1/corrections", method="POST", body={
            "request_type": "general", "category": "gameplay", "value": "Revisar la legibilidad."})
        self.assertEqual(status, 201)
        self.assertEqual(json.loads(raw)["kind"], "general_request")
        with self.app.connect() as conn:
            row = conn.execute("SELECT request_type,category FROM correction_requests ORDER BY id DESC LIMIT 1").fetchone()
        self.assertEqual(tuple(row), ("general", "gameplay"))

    def test_visual_lock_uses_specialist_identity_gate_not_owner_perceptual_review(self):
        self.assertEqual(_visual_lock({"lifecycle": "candidate", "qa": {"perceptual": {"state": "pass"}}}), "NOT_VERIFIED")

    def test_receipt_counts_separate_preview_from_complete_delivery(self):
        rows = [
            {"eligible_for_owner_decision": False, "artifacts": [{"available": True}, {"available": True}],
             "visible_artifacts": [{"available": True}], "exact_duplicate_records_suppressed": 0},
            {"eligible_for_owner_decision": False, "artifacts": [{"available": True}, {"available": False}],
             "visible_artifacts": [{"available": True}], "exact_duplicate_records_suppressed": 0},
        ]
        with patch("review_center.delivery_updates", return_value=rows):
            counts = review_center_data(self.app)["counts"]
        self.assertEqual(counts["deliveries_with_preview"], 2)
        self.assertEqual(counts["deliveries_complete_receipt"], 1)
        self.assertEqual(counts["deliveries_incomplete_receipt"], 1)
        self.assertEqual((counts["delivery_artifacts_total"], counts["delivery_artifacts_available"],
                          counts["delivery_artifacts_missing"]), (4, 3, 1))

    def test_general_observations_route_by_defect_not_generic_gameplay_category(self):
        samples = [
            ("los skills quedan detrás del personaje", "RB04"),
            ("la acción de observar hace ataque", "RB06"),
            ("Tovan debe caminar hasta la cueva", "RB08"),
            ("el texto deja mucho espacio vacío", "RB07"),
            ("Ivar no aparece en la conversación", "RB05"),
            ("agregar lluvia al escenario", "RB02"),
        ]
        for value, expected in samples:
            with self.subTest(value=value):
                actual, _, _ = _suggest_general_owner({"request_type": "general", "category": "gameplay", "value": value})
                self.assertEqual(actual, expected)

    def test_manifest_can_show_a_watch_preview_without_making_it_the_approval_target(self):
        artifacts = [
            {"artifact_id": "master", "role": "master", "path": "master.png", "sha256": "a" * 64},
            {"artifact_id": "watch", "role": "preview", "path": "watch.png", "sha256": "b" * 64},
        ]
        with patch("review_center._review_artifact", side_effect=lambda app, item: {
                **item, "available": True, "url": "/preview"}):
            row = _make_delivery(self.app, record_id="fixture:reveal:v001", title="Reveal",
                discipline="RB05", category="creature", revision="v001", pr=335,
                lifecycle="candidate", approval={"scope": "art"}, qa={}, production={},
                artifacts=artifacts, source_manifest="fixture.json", decision_scope="art",
                presentation_artifact_id="watch")
        self.assertEqual(row["primary"]["artifact_id"], "master")
        self.assertEqual(row["presentation_artifact"]["artifact_id"], "watch")
        self.assertFalse(row["decision_required"])
        self.assertEqual(_visual_lock({"lifecycle": "candidate", "qa": {"visual_lock": {"state": "pass"},
                                                                          "perceptual": {"state": "not_verified"}}}), "PASS")
        self.assertEqual(_visual_lock({"lifecycle": "candidate", "qa": {"visual_lock": {"state": "fail"},
                                                                          "perceptual": {"state": "pass"}}}), "FAIL")

    def test_preview_only_delivery_is_visible_but_never_an_approval_target(self):
        artifacts = [{"artifact_id": "anchor-review", "role": "preview", "path": "anchor-review.png",
                      "sha256": "c" * 64, "asset_id": "anchor-preview-id", "version": "v001"}]
        with patch("review_center._review_artifact", side_effect=lambda app, item: {
                **item, "available": True, "url": "/preview"}):
            row = _make_delivery(self.app, record_id="RB02:santuario-anchors:v001",
                title="Santuario · anclas de actividad", discipline="RB02", category="environment",
                revision="v001", pr=79, lifecycle="candidate", approval={"scope": "functional"},
                qa={}, production={}, artifacts=artifacts, source_manifest="anchors.json",
                decision_scope="functional")
        self.assertEqual(row["primary"]["artifact_id"], "anchor-review")
        self.assertTrue(row["primary"]["available"])
        self.assertFalse(row["decision_required"])
        self.assertFalse(row["eligible_for_owner_decision"])

    def test_delivery_manifest_identity_is_authoritative_over_catalog_match(self):
        rel = "design/candidates/same-file.gif"
        target = self.app.drive_root / rel
        target.parent.mkdir(parents=True)
        raw = b"GIF89a" + struct.pack("<HH", 1, 1) + b"\x00\x00\x00"
        target.write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        catalog_item = {"id": "catalog-id", "version": "catalog-v1", "label": "Catalog label",
                        "source": "drive", "source_path": rel, "sha256": digest}
        artifact = {"artifact_id": "preview", "asset_id": "delivery:exact-id", "version": "v017",
                    "role": "preview", "path": rel, "sha256": digest, "bytes": len(raw),
                    "dimensions": [1, 1], "mime": "image/gif"}
        with patch.object(self.app, "assets", return_value=[catalog_item]):
            exact = _review_artifact(self.app, artifact)
            legacy = _review_artifact(self.app, {**artifact, "asset_id": None, "version": None})
        self.assertTrue(exact["available"])
        self.assertEqual((exact["asset_id"], exact["version"]), ("delivery:exact-id", "v017"))
        self.assertEqual(exact["label"], "Catalog label")
        self.assertEqual((legacy["asset_id"], legacy["version"]), ("catalog-id", "catalog-v1"))

    def test_historical_story_character_request_routes_to_rb03_backlog(self):
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(id,asset_id,value,principal,created_at,category,request_type) VALUES(?,?,?,?,?,?,?)",
                         (9, "general:test-story", "Falta crear un personaje fanático de la historia antigua.",
                          OWNER, "2026-12-12T00:00:00Z", "characters", "general"))
        status, raw, _, _ = self.call("/api/v1/review-center")
        self.assertEqual(status, 200)
        item = next(row for row in json.loads(raw)["corrections"] if row["id"] == 9)
        self.assertEqual(item["responsibility"]["primary"], "RB03")
        self.assertEqual(item["responsibility"]["supporting"], [])

    def test_explicit_assignment_overrides_suggested_discipline(self):
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,request_type,category) VALUES(?,?,?,?,?,?)",
                         ("general:test-assignee", "Revisar el ritmo de la escena.", OWNER,
                          "2026-12-14T00:00:00Z", "general", "gameplay"))
            correction_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        status, _, _, _ = self.call("/api/v1/corrections/status", method="POST", body={
            "correction_id": correction_id, "state": "assigned", "responsible": "RB11",
            "note": "RB11 confirma recepción y asume el trabajo."})
        self.assertEqual(status, 201)
        status, raw, _, _ = self.call("/api/v1/review-center")
        self.assertEqual(status, 200)
        item = next(row for row in json.loads(raw)["corrections"] if row["id"] == correction_id)
        self.assertEqual(item["state"], "assigned")
        self.assertEqual(item["responsibility"]["primary"], "RB11")
        self.assertIn("el estado no acredita inicio del trabajo", item["responsibility"]["reason"])

    def test_detail_api_resolves_exact_id_without_catalog_prefetch(self):
        asset = self.assets[-1]
        status, raw, _, _ = self.call(f"/api/v1/assets/by-id/{asset['id']}")
        self.assertEqual(status, 200)
        item = json.loads(raw)
        self.assertEqual(item["id"], asset["id"])
        self.assertIn(f"/api/v1/assets/{asset['id']}/file", item["url"])
        self.assertEqual(self.call("/api/v1/assets/by-id/not-an-exact-id")[0], 404)

    def test_review_build_manifests_are_separate_from_main_sync_checkout(self):
        other_source = self.data / "canonical-main-checkout"
        app = StudioApplication(self.data, base_path="/studio",
                                allowed_users={OWNER}, repo_root=other_source)
        self.assertEqual(app.repo_root, other_source.resolve())
        self.assertNotEqual(app.review_root, app.repo_root)
        self.assertTrue((app.review_root / "design/studio/overrides/rb08-v001.json").is_file())

    def test_exact_decision_replay_does_not_create_duplicate_event(self):
        asset = self.assets[0]
        body = {"asset_id": asset["id"], "artifact_revision": asset["version"],
                "artifact_sha256": asset["sha256"], "decision": "approved", "scope": "art",
                "justification": "Decisión aislada de prueba.", "evidence_reference": "test fixture",
                "confirmed": True}
        self.assertEqual(self.call("/api/v1/decisions", method="POST", body=body)[0], 201)
        status, raw, _, _ = self.call("/api/v1/decisions", method="POST", body=body)
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(raw)["duplicate"])
        with self.app.connect() as conn:
            count = conn.execute("SELECT count(*) FROM review_decisions WHERE asset_id=? AND artifact_sha256=? AND revision=? AND scope='art'",
                                 (asset["id"], asset["sha256"], asset["version"])).fetchone()[0]
        self.assertEqual(count, 1)

    def test_invalid_general_category_and_unconfirmed_assignment_are_rejected(self):
        self.assertEqual(self.call("/api/v1/corrections", method="POST", body={
            "request_type": "general", "category": "invented", "value": "Revisar."})[0], 400)
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,request_type,category) VALUES(?,?,?,?,?,?)",
                         ("general:test-review", "Mejora test", "owner", "2026-12-11T00:00:00+00:00", "general", "gameplay"))
            correction_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        status, _, _, _ = self.call("/api/v1/corrections/status", method="POST", body={
            "correction_id": correction_id, "state": "assigned", "note": "No hay confirmación.", "responsible": ""})
        self.assertEqual(status, 400)
        with self.app.connect() as conn:
            events = conn.execute("SELECT count(*) FROM correction_status_events WHERE correction_id=?", (correction_id,)).fetchone()[0]
        self.assertEqual(events, 0)

    def test_status_history_is_append_only_and_rejects_invalid_transition(self):
        with self.app.connect() as conn:
            conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,request_type,category) VALUES(?,?,?,?,?,?)",
                         ("general:test-transition", "Mejora test", "owner", "2026-12-11T00:00:00+00:00", "general", "interface"))
            correction_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        body = {"correction_id": correction_id, "state": "blocked", "note": "Dependencia externa confirmada."}
        self.assertEqual(self.call("/api/v1/corrections/status", method="POST", body=body)[0], 201)
        self.assertEqual(self.call("/api/v1/corrections/status", method="POST", body=body)[0], 400)
        with self.app.connect() as conn:
            events = conn.execute("SELECT state,note FROM correction_status_events WHERE correction_id=? ORDER BY id", (correction_id,)).fetchall()
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0][0], "blocked")

    def test_explicit_exact_approval_closes_ready_correction(self):
        asset = self.assets[0]
        status, raw, _, _ = self.call("/api/v1/corrections", method="POST", body={
            "asset_id": asset["id"], "artifact_revision": asset["version"],
            "artifact_sha256": asset["sha256"], "value": "Revisar candidato."})
        self.assertEqual(status, 201)
        correction_id = json.loads(raw)["id"] if "id" in json.loads(raw) else None
        if correction_id is None:
            with self.app.connect() as conn:
                correction_id = conn.execute("SELECT max(id) FROM correction_requests").fetchone()[0]
        status, _, _, _ = self.call("/api/v1/corrections/status", method="POST", body={
            "correction_id": correction_id, "state": "assigned", "note": "Custodio confirma recepción.", "responsible": "RB08"})
        self.assertEqual(status, 201)
        status, _, _, _ = self.call("/api/v1/corrections/status", method="POST", body={
            "correction_id": correction_id, "state": "in_progress", "note": "Corrección iniciada.", "responsible": "RB08"})
        self.assertEqual(status, 201)
        status, _, _, _ = self.call("/api/v1/corrections/status", method="POST", body={
            "correction_id": correction_id, "state": "ready_for_review", "note": "PR y candidato registrados.",
            "linked_asset_id": asset["id"], "linked_revision": asset["version"],
            "linked_sha256": asset["sha256"], "evidence_reference": "PR fixture"})
        self.assertEqual(status, 201)
        status, _, _, _ = self.call("/api/v1/decisions", method="POST", body={
            "asset_id": asset["id"], "artifact_revision": asset["version"],
            "artifact_sha256": asset["sha256"], "decision": "approved", "scope": "art",
            "justification": "Aprobación explícita de prueba.", "evidence_reference": "PR fixture", "confirmed": True})
        self.assertEqual(status, 201)
        with self.app.connect() as conn:
            states = [r[0] for r in conn.execute("SELECT state FROM correction_status_events WHERE correction_id=? ORDER BY id", (correction_id,))]
        self.assertEqual(states, ["assigned", "in_progress", "ready_for_review", "closed_by_approval"])



    def test_approval_rejection_reapproval_is_not_a_historical_duplicate(self):
        asset = self.assets[0]
        body = {"asset_id": asset["id"], "artifact_revision": asset["version"],
                "artifact_sha256": asset["sha256"], "scope": "art",
                "justification": "Decisión de prueba.", "evidence_reference": "fixture",
                "confirmed": True}
        for decision in ("approved", "rejected", "approved"):
            status, raw, _, _ = self.call("/api/v1/decisions", method="POST",
                                           body={**body, "decision": decision})
            self.assertEqual(status, 201, raw)
        status, raw, _, _ = self.call("/api/v1/decisions", method="POST",
                                       body={**body, "decision": "approved"})
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(raw)["duplicate"])
        with self.app.connect() as conn:
            rows = conn.execute("SELECT id,decision,prior_decision_id FROM review_decisions WHERE asset_id=? ORDER BY id",
                                (asset["id"],)).fetchall()
        self.assertEqual([r["decision"] for r in rows], ["approved", "rejected", "approved"])
        self.assertEqual(rows[2]["prior_decision_id"], rows[1]["id"])
        self.assertEqual(rows[1]["prior_decision_id"], rows[0]["id"])

    def test_reapproval_closes_new_ready_correction_on_same_exact_bytes(self):
        asset = self.assets[0]
        body = {"asset_id": asset["id"], "artifact_revision": asset["version"],
                "artifact_sha256": asset["sha256"], "scope": "art", "decision": "approved",
                "justification": "Decisión de prueba.", "evidence_reference": "fixture",
                "confirmed": True}
        self.assertEqual(self.call("/api/v1/decisions", method="POST", body=body)[0], 201)
        # A corrected presentation can reuse exactly the same artwork.
        with self.app.connect() as conn:
            correction = conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,request_type,category) VALUES(?,?,?,?,?,?)",
                ("general:fixture", "Corregir la presentación", OWNER, "2026-12-15T00:00:00Z", "general", "gameplay")).lastrowid
            conn.execute("INSERT INTO correction_status_events(correction_id,state,note,linked_asset_id,linked_revision,linked_sha256,principal,created_at) VALUES(?,?,?,?,?,?,?,?)",
                (correction, "ready_for_review", "Prueba de presentación", asset["id"], asset["version"], asset["sha256"], OWNER, "2026-12-15T00:01:00Z"))
        self.assertEqual(self.call("/api/v1/decisions", method="POST", body=body)[0], 201)
        with self.app.connect() as conn:
            row = conn.execute("SELECT state FROM correction_status_events WHERE correction_id=? ORDER BY id DESC LIMIT 1",
                               (correction,)).fetchone()
        self.assertEqual(row["state"], "closed_by_approval")
        self.assertEqual(self.call("/api/v1/decisions", method="POST", body=body)[0], 200)

    def test_frame_cache_uses_content_hash_and_rejects_out_of_range(self):
        # Same stable catalogue ID, different GIF bytes and cached frame sets.
        item = {"id": "a" * 64, "sha256": "b" * 64, "frame_count": 2,
                "width_px": 410, "height_px": 502}
        root = self.app.thumbnail_dir / "frames" / item["id"]
        old = root / "frame-001.png"
        old.parent.mkdir(parents=True, exist_ok=True)
        old.write_bytes(b"legacy-old-frame")
        current = root / item["sha256"] / "frame-001.png"
        current.parent.mkdir(parents=True)
        current.write_bytes(b"exact-new-frame")
        outside = current.with_name("frame-003.png")
        outside.write_bytes(b"stale-out-of-range")
        handler = object.__new__(StudioRequestHandler)
        handler.server = self.server
        gif = self.data / "test.gif"
        gif.write_bytes(b"test-gif")
        with patch.object(self.app, "resource_path", return_value=gif):
            self.assertEqual(handler.catalog_frame_path(item, 1), current)
            self.assertIsNone(handler.catalog_frame_path(item, 3))


    def test_file_drift_blocks_view_and_approval_until_catalog_reconciled(self):
        original = b"catalogue version one"
        changed = b"different file bytes"
        rel = "design/existing-test.png"
        target = self.app.drive_root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(original)
        asset = {"id": "d" * 64, "source": "drive", "source_path": rel,
                 "sha256": hashlib.sha256(original).hexdigest(), "size_bytes": len(original),
                 "version": "v001", "resource_type": "image", "mime": "image/png",
                 "category": "creature", "status": "Candidato", "name": target.name}
        self.app.catalog_path.write_text(json.dumps({"assets": [asset]}))
        endpoint = f"/api/v1/assets/{asset['id']}/file"
        status, raw, _, headers = self.call(endpoint)
        self.assertEqual((status, raw), (200, original))
        self.assertIn("no-cache", headers["Cache-Control"])
        target.write_bytes(changed)
        self.assertEqual(self.call(endpoint)[0], 409)
        body = {"asset_id": asset["id"], "artifact_revision": asset["version"],
                "artifact_sha256": asset["sha256"], "scope": "art", "decision": "approved",
                "justification": "Intento de decisión", "evidence_reference": "fixture", "confirmed": True}
        self.assertEqual(self.call("/api/v1/decisions", method="POST", body=body)[0], 409)
        with self.app.connect() as conn:
            self.assertEqual(conn.execute("SELECT count(*) FROM review_decisions WHERE asset_id=?",
                                          (asset["id"],)).fetchone()[0], 0)

if __name__ == "__main__":
    unittest.main()
