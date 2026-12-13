from __future__ import annotations

import json
import unittest
import tempfile
import threading
import urllib.request
from pathlib import Path
from unittest.mock import patch

from .test_portal import OWNER, write_fixture_package
from app import LimitedThreadingHTTPServer, StudioApplication
from collection import SECTIONS, _approval, _section_for, collection_data, dimensional_gate_state


class VisualCollectionTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="nexus-collection-test-")
        self.data=Path(self.temp.name)
        self.assets,self.package=write_fixture_package(self.data)
        self.app=StudioApplication(self.data,base_path="/studio",allowed_users={OWNER})
        self.server=LimitedThreadingHTTPServer(("127.0.0.1",0),self.app)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.url=f"http://127.0.0.1:{self.server.server_address[1]}/studio"
        self.origin=f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join(timeout=3);self.temp.cleanup()

    def call(self,path):
        req=urllib.request.Request(self.url+path,headers={"Tailscale-User-Login":OWNER,"Origin":self.origin})
        with urllib.request.urlopen(req,timeout=10) as response:
            return response.status,response.read(),response.headers.get("Content-Type",""),response.headers

    def test_catalog_sections_are_explicit_and_exclude_non_visual_rows(self):
        self.assertEqual([row["id"] for row in SECTIONS],
                         ["raiders", "npcs", "bestiary", "skills", "animations", "scenes", "equipment"])
        self.assertEqual(_section_for({"resource_type": "document", "discipline": "RB01"}), None)
        self.assertEqual(_section_for({"resource_type": "image", "source_path": "design/npcs/a01/maela.png"}), "npcs")
        self.assertEqual(_section_for({"resource_type": "image", "source_path": "design/enemies/centinela.png"}), "bestiary")
        self.assertEqual(_section_for({"resource_type": "image", "source_path": "design/characters/tovan/walk.gif"}), "raiders")
        self.assertEqual(_section_for({"resource_type": "image", "source_path": "design/effects/G01.png"}), "skills")
        self.assertEqual(_section_for({"resource_type": "image", "source_path": "design/maps/posada.png"}), "scenes")

    def test_correction_state_is_exact_to_id_revision_and_hash_and_never_inherited(self):
        row = {"id":"meditate", "version":"v017", "source_path": "design/tovan/meditate-v017.gif", "sha256": "b" * 64,
               "status": "Candidato"}
        decisions = {(row["id"], row["version"], row["sha256"], "art"): {"decision": "approved", "created_at": "2026-12-01"}}
        corrections = {(row["id"], row["version"], row["sha256"]): {"id": 8, "created_at": "2026-12-02"}}
        self.assertEqual(_approval(row, decisions, corrections)[0], "Corrección solicitada")
        self.assertEqual(_approval(dict(row,version="v018"), decisions, corrections)[0], "Candidato")
        self.assertEqual(_approval(row, decisions, {}, "perceptual")[0], "Candidato")
        self.assertEqual(_approval(row, decisions, {})[0], "Aprobado · propietario")
        other = {**row, "sha256": "c" * 64}
        self.assertEqual(_approval(other, decisions, corrections)[0], "Candidato")
        self.assertEqual(_approval(row, {}, {})[0], "Candidato")

    def test_collection_api_keeps_existing_visual_records_and_reports_groups(self):
        records = [
            {"id": "a" * 64, "resource_type": "image", "source_path": "design/characters/ursak/tovan/portrait-neutral.png",
             "discipline": "RB01", "entity": "Tovan", "label": "Tovan retrato neutral", "sha256": "a" * 64,
             "version": "v001", "status": "Aprobado"},
            {"id": "b" * 64, "resource_type": "image", "source_path": "design/npcs/a01/maela-neutral.png",
             "discipline": "RB05", "entity": "Maela", "label": "Maela neutral", "sha256": "b" * 64,
             "version": "v001", "status": "Candidato"},
            {"id": "c" * 64, "resource_type": "document", "source_path": "docs/test.md",
             "discipline": "RB03", "label": "Narrativa", "sha256": "c" * 64, "version": "v001", "status": "Aprobado"},
        ]
        scene_gate=[{"primary":{"source_path":records[0]["source_path"],"sha256":records[0]["sha256"],
                     "asset_id":records[0]["id"],"version":records[0]["version"],"available":True},
                     "visual_lock":"PASS","eligible_for_owner_decision":False}]
        with patch.object(self.app, "assets", return_value=records), \
             patch.object(self.app, "resource_path", return_value=Path(self.temp.name)/"verified-image.png"), \
             patch("review_center.delivery_updates", return_value=scene_gate):
            (Path(self.temp.name)/"verified-image.png").write_bytes(b"test")
            data = collection_data(self.app, section="raiders", view="approved")
            candidates = collection_data(self.app, section="npcs", view="candidates")
            overview = collection_data(self.app, include_recent=False)
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["groups"][0]["label"], "Tovan")
        self.assertEqual(candidates["groups"][0]["label"], "Maela")
        self.assertEqual(overview["sections"], SECTIONS)
        self.assertEqual(overview["recent"], [])
        status, raw, _, _ = self.call("/api/v1/collection?section=skills")
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(raw)["skillbook"]["families"]), 21)
        candidate = self.app.asset_detail(self.assets[0]["id"])
        self.assertFalse(candidate["decision_required"])
        exact={"id":"d"*64,"sha256":"e"*64,"version":"v002","status":"Candidato",
               "resource_type":"image","label":"Tovan pose candidata","name":"tovan-pose-v002.png",
               "source_path":"design/characters/tovan/pose-v002.png","source":"github"}
        with patch.object(self.app,"asset",return_value=exact), \
             patch.object(self.app,"visual_decision_gate",return_value={"visual_lock":"FAIL","available":True,"blocker":"Visual Lock FAIL"}):
            blocked=self.app.asset_detail(exact["id"])
        self.assertFalse(blocked["decision_required"])
        self.assertEqual(blocked["visual_lock"],"FAIL")


class DimensionAuditTests(unittest.TestCase):
    def test_dimensional_gate_never_passes_with_unverified_assets(self):
        self.assertEqual(dimensional_gate_state({"PASS":90,"FAIL":0,"NOT_VERIFIED":533}),"NOT_VERIFIED")
        self.assertEqual(dimensional_gate_state({"PASS":90,"FAIL":1,"NOT_VERIFIED":0}),"FAIL")
        self.assertEqual(dimensional_gate_state({"PASS":90,"FAIL":0,"NOT_VERIFIED":0}),"PASS")

    def test_explicit_watch_profile_fails_wrong_canvas_and_unknown_stays_unverified(self):
        import hashlib
        import tempfile
        from pathlib import Path
        from PIL import Image
        import sys
        from pathlib import Path as P
        sys.path.insert(0, str(P(__file__).resolve().parents[2] / "tools/nexus-studio"))
        from audit_dimensions import audit
        from audit_dimensions import profile
        self.assertEqual(profile({"source_path":"design/characters/tovan/portraits/tovan-128x128.png",
                                  "resource_type":"image","width_px":128,"height_px":128,
                                  "frame_count":1})[0], "runtime_portrait_128")
        self.assertEqual(profile({"source_path":"design/characters/tovan/atlas.png","frame_count":12})[0],
                         "atlas_or_sequence")
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); (root/"design/previews").mkdir(parents=True)
            wrong=root/"design/previews/scene-410x502.png";Image.new("RGBA",(20,20)).save(wrong)
            unknown=root/"design/previews/illustration.png";Image.new("RGBA",(20,20)).save(unknown)
            rows=[]
            for idx,path in enumerate((wrong,unknown)):
                raw=path.read_bytes();rows.append({"id":str(idx),"source":"github","source_path":path.relative_to(root).as_posix(),
                    "resource_type":"image","name":path.name,"sha256":hashlib.sha256(raw).hexdigest(),
                    "size_bytes":len(raw),"width_px":20,"height_px":20})
            catalog=root/"catalog.json";catalog.write_text(json.dumps({"assets":rows}))
            report=audit(catalog,root,root,root)
            self.assertEqual([r["state"] for r in report["results"]],["FAIL","NOT_VERIFIED"])
