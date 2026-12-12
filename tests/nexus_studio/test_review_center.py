from __future__ import annotations

import json
import tempfile
import threading
import sqlite3
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from .test_portal import OWNER, write_fixture_package
from app import LimitedThreadingHTTPServer, StudioApplication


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
        self.assertIn("history", data)
        status, raw, _, _ = self.call("/api/v1/corrections", method="POST", body={
            "request_type": "general", "category": "gameplay", "value": "Revisar la legibilidad."})
        self.assertEqual(status, 201)
        self.assertEqual(json.loads(raw)["kind"], "general_request")
        with self.app.connect() as conn:
            row = conn.execute("SELECT request_type,category FROM correction_requests ORDER BY id DESC LIMIT 1").fetchone()
        self.assertEqual(tuple(row), ("general", "gameplay"))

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


if __name__ == "__main__":
    unittest.main()
