from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))

from app import LimitedThreadingHTTPServer, StudioApplication  # noqa: E402
from import_package import PackageError, import_package, safe_member_name  # noqa: E402


OWNER = "owner@example.invalid"


def write_fixture_package(data: Path) -> tuple[list[dict], Path]:
    root = data / "package-ola5"
    (root / "assets").mkdir(parents=True)
    assets = []
    specifications = [
        ("t01-review.gif", "T01", "image/gif", "RB08 — Animation Lab", "Candidato", [410,502], 2),
        ("camera-c.png", "Cámara C", "image/png", "RB07 — Combate", "En revisión", [410,502], 1),
        ("context-v004.png", "CONTEXTO v004", "image/png", "RB07 — Combate", "Candidato", [410,502], 1),
        ("context-v004.gif", "CONTEXTO v004 GIF", "image/gif", "RB07 — Combate", "Candidato", [410,502], 2),
        ("context-v004-overlay.png", "Overlay técnico", "image/png", "RB07 — Combate", "Candidato", [410,502], 1),
        ("k0-dark-light-c-review.png", "K0 review", "image/png", "RB11 — QA", "Candidato", [2688,1012], 1),
        ("k1-k2-defect-regions.png", "K1/K2 defectos", "image/png", "RB11 — QA", "En revisión", [1344,864], 1),
    ]
    for i, (filename,label,mime,discipline,status,dimensions,frames) in enumerate(specifications):
        raw = f"test-only-asset-{i}".encode()
        digest = hashlib.sha256(raw).hexdigest()
        asset_file = f"assets/{digest}{Path(filename).suffix}"
        (root / asset_file).write_bytes(raw)
        assets.append({"id":digest,"filename":filename,"label":label,"mime":mime,"bytes":len(raw),
                       "sha256":digest,"dimensions":dimensions,"frames":frames,"frame_delays_ms":None,
                       "status":status,"source_state":"test-only","discipline":discipline,
                       "version":"Ola 5 / RuneMotion M0.1","source":"fixture","source_date":"2026-12-09",
                       "package_pr":"https://github.com/harrysxavio/nexus01/pull/38","notes":[],
                       "file":asset_file,"frame_dir":None})
    (root / "catalog.json").write_text(json.dumps({"assets":assets}),encoding="utf-8")
    manifest={"schema":"test-only","scene":"A20.S04","layout":{"canvas":[410,502]},"assets":assets}
    replays={"A":{},"B":{},"O":{}}
    evidence={"manifest":manifest,"archive_sha256":"a"*64,"archive_bytes":100,
              "package_pr":"https://github.com/harrysxavio/nexus01/pull/38","replays":replays,
              "limitations":{"K0":"static","H02":"blocked","RM09":"fixture"}}
    (root / "evidence.json").write_text(json.dumps(evidence),encoding="utf-8")
    return assets,root


class PortalHTTPIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="nexus-studio-test-")
        self.data=Path(self.temp.name)
        self.assets,self.package=write_fixture_package(self.data)
        self.app=StudioApplication(self.data,base_path="/studio",allowed_users={OWNER})
        self.server=LimitedThreadingHTTPServer(("127.0.0.1",0),self.app)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.url=f"http://127.0.0.1:{self.server.server_address[1]}/studio"
        self.origin=f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join(timeout=3)
        self.temp.cleanup()

    def call(self,path,*,method="GET",body=None,identity=OWNER,origin=True):
        headers={}
        if identity is not None: headers["Tailscale-User-Login"]=identity
        if origin: headers["Origin"]=self.origin
        data=None if body is None else json.dumps(body).encode()
        if data is not None: headers["Content-Type"]="application/json"
        req=urllib.request.Request(self.url+path,data=data,headers=headers,method=method)
        try:
            with urllib.request.urlopen(req,timeout=10) as response:
                payload=response.read()
                content_type=response.headers.get("Content-Type","")
                return response.status,payload,content_type,response.headers
        except urllib.error.HTTPError as exc:
            return exc.code,exc.read(),exc.headers.get("Content-Type",""),exc.headers

    def test_tailscale_identity_is_required_and_allowlisted(self):
        self.assertEqual(self.call("/")[0],200)
        self.assertEqual(self.call("/",identity=None)[0],401)
        self.assertEqual(self.call("/",identity="other@example.invalid")[0],403)
        self.assertIn(b"NEXUS Studio",self.call("/")[1])

    def test_real_resource_bytes_are_served_by_sha_and_outside_repo(self):
        asset=self.assets[2]
        status,raw,content_type,_=self.call(f"/api/v1/assets/{asset['id']}/file")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),asset["sha256"])
        self.assertEqual(content_type,"image/png")
        listing=json.loads(self.call("/api/v1/assets")[1])["assets"]
        self.assertEqual(len(listing),7)

    def test_owner_can_record_comment_and_status_without_changing_asset(self):
        asset=self.assets[1]
        original=(self.package/asset["file"]).read_bytes()
        status,_,_,_=self.call("/api/v1/reviews",method="POST",body={"asset_id":asset["id"],"kind":"comment","value":"Revisar encuadre."})
        self.assertEqual(status,201)
        status,_,_,_=self.call("/api/v1/reviews",method="POST",body={"asset_id":asset["id"],"kind":"status","value":"Bloqueado"})
        self.assertEqual(status,201)
        events=json.loads(self.call(f"/api/v1/reviews?asset_id={asset['id']}")[1])["events"]
        self.assertEqual(len(events),2)
        listing=json.loads(self.call("/api/v1/assets")[1])["assets"]
        self.assertEqual(next(x for x in listing if x["id"]==asset["id"])["status"],"Bloqueado")
        self.assertEqual((self.package/asset["file"]).read_bytes(),original)

    def test_write_requires_same_origin_and_rejects_unknown_states(self):
        asset=self.assets[0]
        body={"asset_id":asset["id"],"kind":"status","value":"Canon"}
        self.assertEqual(self.call("/api/v1/reviews",method="POST",body=body,origin=False)[0],403)
        body["value"]="Aprobado"
        self.assertEqual(self.call("/api/v1/reviews",method="POST",body=body)[0],201)
        self.assertEqual(self.call("/api/v1/reviews",method="POST",body={"asset_id":"../etc/passwd","kind":"comment","value":"x"})[0],404)

    def test_web_simulator_calls_existing_cli_persists_and_resumes(self):
        status,raw,_,_=self.call("/api/v1/simulator/start",method="POST",body={"fixture":"RM09_A"})
        self.assertEqual(status,201)
        first=json.loads(raw);sid=first["session_id"]
        self.assertEqual(first["result"]["presentation"]["text_id"],"threat")
        status,raw,_,_=self.call(f"/api/v1/simulator/sessions/{sid}/submit",method="POST",body={"intervention":"A"})
        self.assertEqual(status,200)
        a=json.loads(raw)["result"]
        self.assertTrue(a["event"]["persisted"])
        self.assertFalse(a["event"]["campaign_write"])
        self.assertEqual(a["presentation"]["boundary"],"TECH_CHECKPOINT")
        self.assertTrue(a["presentation"]["fallback"])
        status,raw,_,_=self.call(f"/api/v1/simulator/sessions/{sid}")
        reopened=json.loads(raw)["result"]
        self.assertEqual(status,200)
        self.assertEqual(reopened["event"]["resolved_action"],"evade")
        self.assertEqual(reopened["status"],"replay")
        status,raw,_,_=self.call(f"/api/v1/simulator/sessions/{sid}/skip",method="POST",body={})
        skipped=json.loads(raw)["result"]
        self.assertEqual(status,200)
        self.assertEqual(skipped["presentation"]["boundary"],"TECH_CHECKPOINT")
        self.assertFalse(skipped["event"]["campaign_write"])
        status,raw,_,_=self.call("/api/v1/simulator/start",method="POST",body={"fixture":"RM09_B"})
        sid_b=json.loads(raw)["session_id"]
        status,raw,_,_=self.call(f"/api/v1/simulator/sessions/{sid_b}/submit",method="POST",body={"intervention":"B"})
        b=json.loads(raw)["result"]
        self.assertNotEqual(a["presentation"]["result"],b["presentation"]["result"])
        self.assertEqual(b["presentation"]["result"],"DEFEND_OK_NO_COUNTER")
        self.assertEqual(status,200)


class ImportSafetyTests(unittest.TestCase):
    def test_archive_paths_reject_parent_traversal_and_absolute_names(self):
        for name in ("../escape", "/absolute", "assets/../../x", "assets\\bad"):
            with self.subTest(name=name),self.assertRaises(PackageError):
                safe_member_name(name)

    def test_real_ola5_package_hashes_and_frames_when_path_is_supplied(self):
        source=os.environ.get("NEXUS_STUDIO_SOURCE_ZIP")
        if not source:
            self.skipTest("set NEXUS_STUDIO_SOURCE_ZIP to verify the private real package")
        with tempfile.TemporaryDirectory(prefix="nexus-studio-import-") as temp:
            result=import_package(Path(source),Path(temp))
            self.assertEqual(result["assets"],7)
            self.assertEqual(result["archive_sha256"],"ba384c60b71e5458490d7f73688e5aac91a84d4c413f98114b4a2fd73bd628ee")
            self.assertEqual(result["gif_frames_extracted"],2)
            manifest=json.loads((Path(result["private_path"])/"evidence.json").read_text())
            self.assertEqual(len(manifest["manifest"]["assets"]),7)
            self.assertFalse(manifest["manifest"]["G01_visible"])
            self.assertEqual(manifest["layout_spec"]["spec"]["ui"]["header"],[24,12,386,46])
            app=StudioApplication(Path(temp),base_path="/studio",allowed_users={OWNER})
            server=LimitedThreadingHTTPServer(("127.0.0.1",0),app)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                url=f"http://127.0.0.1:{server.server_address[1]}/studio/api/v1/assets"
                req=urllib.request.Request(url,headers={"Tailscale-User-Login":OWNER})
                with urllib.request.urlopen(req,timeout=5) as response:
                    served=json.loads(response.read())["assets"]
                self.assertEqual(len(served),7)
                self.assertEqual({x["sha256"] for x in served},{x["sha256"] for x in manifest["manifest"]["assets"]})
            finally:
                server.shutdown();server.server_close();thread.join(timeout=3)


if __name__=="__main__":
    unittest.main()
