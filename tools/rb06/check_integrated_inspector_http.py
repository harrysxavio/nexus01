"""Run only after staging RB06 integration in an isolated checkout.

Real Studio HTTP + RM09 subprocess + SQLite. Reuse the portal's existing
temporary-package fixture; never use the owner's running Studio or database.
"""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests/nexus_studio"))
import test_portal as fixture


class InspectorHTTPAcceptance(unittest.TestCase):
    setUp = fixture.PortalHTTPIntegrationTests.setUp
    tearDown = fixture.PortalHTTPIntegrationTests.tearDown
    call = fixture.PortalHTTPIntegrationTests.call

    def json_call(self, path, **kwargs):
        status, raw, _, headers = self.call(path, **kwargs)
        return status, json.loads(raw), headers

    def start(self):
        status, data, _ = self.json_call("/api/v1/a01/start", method="POST", body={})
        self.assertEqual(status, 201, data)
        return data["session_id"]

    def inspect(self, sid, revision, **kwargs):
        return self.json_call(f"/api/v1/a01/sessions/{sid}/inspector?revision={revision}", **kwargs)

    def act(self, sid, action, revision):
        status, data, _ = self.json_call(f"/api/v1/a01/sessions/{sid}/action", method="POST",
                                         body={"action":action,"expected_revision":revision})
        self.assertEqual(status, 200, data)
        return data["result"]

    def rows(self, sid):
        # Inspect both authoritative game rows and the existing registry cache.
        with closing(sqlite3.connect(self.app.bridge.database_for(sid).resolve().as_uri()+"?mode=ro", uri=True)) as db:
            game = tuple(db.execute("SELECT * FROM "+table+" ORDER BY 1,2").fetchall()
                         for table in ("lab_states","lab_events","encounters","events"))
        with closing(sqlite3.connect(self.app.db_path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
            registry = db.execute("SELECT * FROM a01_sessions ORDER BY session_id").fetchall()
        return game, registry

    def test_all_six_routes_and_readonly_inspection(self):
        for clue, knowledge in (("ask_private",["Cartas de otros inviernos"]),
                                ("examine_seal",["Sello y dintel coinciden"]),("observe",[])):
            for choice,memory,chronicle in (("mediate","Una mesa para dos","Mediación consentida"),
                                            ("guard_closed","El sobre cerrado","Custodia de la carta")):
                with self.subTest(clue=clue,choice=choice):
                    sid=self.start()
                    for revision in range(4):
                        if revision:
                            r=self.act(sid,(clue,choice,"close")[revision-1],revision-1)
                            self.assertEqual(r["snapshot"]["revision"],revision)
                        before=self.rows(sid)
                        status,data,headers=self.inspect(sid,revision)
                        self.assertEqual(status,200,data)
                        self.assertEqual(data["session_id"],sid)
                        v=data["inspector"]
                        self.assertEqual(v["status"],"verified",v)
                        self.assertEqual(v["revision"],revision)
                        self.assertEqual(len(v["events"]),revision)
                        self.assertEqual(v["summary"]["knowledge"],knowledge if revision else [])
                        self.assertEqual(v["summary"]["memory"],memory if revision>=2 else None)
                        self.assertEqual(v["summary"]["chronicle"],[chronicle] if revision==3 else [])
                        self.assertIs(v["campaign_write"],False)
                        self.assertIn("no-store",headers.get("Cache-Control",""))
                        self.assertEqual(self.inspect(sid,revision)[1],data)
                        self.assertEqual(self.rows(sid),before)

    def test_auth_revision_scope_and_missing_file(self):
        sid=self.start()
        before=self.rows(sid)
        self.assertEqual(self.inspect(sid,0,identity=None)[0],401)
        self.assertEqual(self.inspect(sid,0,identity="other@example.invalid")[0],403)
        self.assertEqual(self.inspect(sid,"-1")[0],400)
        self.assertEqual(self.inspect(sid,"0&revision=1")[0],400)
        self.assertEqual(self.inspect(sid,"0&path=wrong")[0],400)
        unknown="f"*40
        self.assertEqual(self.inspect(unknown,0)[0],404)
        self.assertFalse(self.app.bridge.database_for(unknown).exists())
        self.assertEqual(self.rows(sid),before)
        self.act(sid,"observe",0)
        status,data,_=self.inspect(sid,0)
        self.assertEqual(status,200)
        self.assertEqual(data["inspector"]["status"],"unconfirmed")
        self.assertIsNone(data["inspector"]["summary"])
        self.assertEqual(data["inspector"]["events"],[])

    def test_session_isolation_and_corrupt_history(self):
        a,b=self.start(),self.start()
        self.act(a,"ask_private",0);self.act(b,"observe",0)
        self.assertEqual(self.inspect(a,1)[1]["inspector"]["summary"]["knowledge"],["Cartas de otros inviernos"])
        self.assertEqual(self.inspect(b,1)[1]["inspector"]["summary"]["knowledge"],[])
        other=self.rows(b)
        with closing(sqlite3.connect(self.app.bridge.database_for(a))) as db:
            db.execute("UPDATE lab_events SET result_json='{}' WHERE namespace='a01'")
            db.commit()
        before=self.rows(a)
        v=self.inspect(a,1)[1]["inspector"]
        self.assertEqual(v["status"],"unconfirmed")
        self.assertIsNone(v["summary"])
        self.assertEqual(v["events"],[])
        self.assertEqual(self.rows(a),before)
        self.assertEqual(self.rows(b),other)

    def test_static_assets_are_authenticated_and_versioned(self):
        status,raw,_,_=self.call("/")
        self.assertEqual(status,200)
        for name in ("a01-inspector.js","a01-inspector.css"):
            self.assertIn(f"./static/{name}?v={self.app.build_id}".encode(),raw)
            self.assertEqual(self.call("/static/"+name)[0],200)
            self.assertEqual(self.call("/static/"+name,identity=None)[0],401)


if __name__ == "__main__":
    unittest.main()
