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
import subprocess
import argparse
import sqlite3
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))

from app import LimitedThreadingHTTPServer, StudioApplication  # noqa: E402
from import_package import PackageError, import_package, safe_member_name  # noqa: E402
from sync_catalog import safe_remote_path  # noqa: E402
from build_catalog import build as build_catalog  # noqa: E402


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

    def test_root_versions_all_static_assets_with_the_current_build_id(self):
        body=self.call("/")[1].decode("utf-8")
        for asset in ("app.css","app.js","a20-battle.js","a20-timing.js","a20-combat-presentation.js","a20-quest.js"):
            self.assertIn(f"./static/{asset}?v={self.app.build_id}",body)
        self.assertNotIn(b"__BUILD_ID__",body.encode("utf-8"))

    def test_a20_timing_script_is_served_and_included_in_build(self):
        status, raw, content_type, _ = self.call("/static/a20-timing.js")
        self.assertEqual(status, 200)
        self.assertIn("javascript", content_type)
        self.assertIn(b"function frameAt", raw)
        self.assertIn(b"a20-timing.js", self.call("/")[1])
        self.assertTrue(self.app.build_id)

    def test_shared_combat_presentation_is_served_and_used_by_both_a20_surfaces(self):
        status, raw, content_type, _ = self.call("/static/a20-combat-presentation.js")
        self.assertEqual(status, 200)
        self.assertIn("javascript", content_type)
        self.assertIn(b"NexusA20CombatPresentation", raw)
        root = self.call("/")[1]
        self.assertIn(b"a20-combat-presentation.js", root)
        quest = (Path(__file__).parents[2] / "tools/nexus-studio/static/a20-quest.js").read_bytes()
        lab = (Path(__file__).parents[2] / "tools/nexus-studio/static/a20-battle.js").read_bytes()
        self.assertIn(b"shared?.render", quest)
        self.assertIn(b"shared?.render", lab)

    def test_a20_playable_text_uses_authored_npc_free_passages(self):
        status, raw, _, _ = self.call("/api/v1/mvp/story")
        self.assertEqual(status, 200)
        payload = json.loads(raw)
        self.assertEqual(payload["schema"], "rb11-a20-playable-text-v001")
        passages = payload["passages"]
        self.assertIn("La Arboleda de las Costillas tenía sus propios sonidos.", passages["forest"])
        self.assertIn("La luz de la entrada se hizo estrecha", passages["gallery_light"])
        source = json.loads((ROOT / "docs/adventures/RB03/RM02_A20_M01.json").read_text(encoding="utf-8"))
        self.assertEqual(passages["chamber"], source["texts"]["chamber"]["text"])
        self.assertNotIn("Edris", json.dumps(passages, ensure_ascii=False))
        self.assertNotIn("Fen", json.dumps(passages, ensure_ascii=False))

    def test_sprite_first_animation_lab_resolves_exact_reference_and_exposes_frames(self):
        manifest=json.loads((ROOT/"prototype/animation-lab/manifest-sprite-first-v001.json").read_text())
        entries=[*manifest["clips"],*manifest["scenes"]]
        catalog=[{"id":f"id-{i}","sha256":entry["sha256"],"source_path":entry["source_path"],
                  "width_px":entry["dimensions"][0],"height_px":entry["dimensions"][1],
                  "frame_count":entry["frames"]} for i,entry in enumerate(entries)]
        with patch.object(self.app,"assets",return_value=catalog):
            status,raw,_,_=self.call("/api/v1/animation-lab/manifest")
        self.assertEqual(status,200)
        result=json.loads(raw)
        self.assertEqual(len(result["clips"]),10)
        self.assertEqual(len(result["scenes"]),7)
        self.assertEqual(result["clips"][0]["asset"]["frame_urls"][0],
                         "/studio/api/v1/assets/id-0/frames/frame-001.png")
        self.assertEqual(self.call("/api/v1/animation-lab/manifest",identity=None)[0],401)

    def test_effects_lab_resolves_registry_paths_and_sha_without_enabling_runtime(self):
        mirror=self.data/"drive-mirror"
        registry=mirror/"design/effects/v025/skills_registry.json"
        registry.parent.mkdir(parents=True)
        record={"revision":"v025","skills":[{"skill_id":"G01","effect_id":"VFX_G01",
                "name":"Sello del guardián","origin":"Raider","mechanic":"BARRIER",
                "description":"Visual QA only","anchor":"candidate","revision":"v002",
                "status":"art_approved","art_approval":"direction_approved",
                "assignment_status":"unassigned","gif":"v002/G01/G01_preview.gif",
                "atlas":"v002/G01/G01_atlas.png"}]}
        registry.write_text(json.dumps(record),encoding="utf-8")
        gif_rel="design/effects/v002/G01/G01_preview.gif"
        atlas_rel="design/effects/v002/G01/G01_atlas.png"
        gif=mirror/gif_rel;atlas=mirror/atlas_rel;gif.parent.mkdir(parents=True)
        gif.write_bytes(b"verified-gif");atlas.write_bytes(b"verified-atlas")
        def asset(path,label):
            raw=(mirror/path).read_bytes();digest=hashlib.sha256(raw).hexdigest()
            return {"id":digest,"source":"drive","source_path":path,"sha256":digest,
                    "label":label,"name":label,"frame_count":2 if path.endswith("gif") else 1,
                    "frame_delays_ms":[80,120] if path.endswith("gif") else [],
                    "width_px":160,"height_px":160}
        catalog=[asset("design/effects/v025/skills_registry.json","registry"),
                 asset(gif_rel,"G01 GIF"),asset(atlas_rel,"G01 atlas")]
        with patch.object(self.app,"assets",return_value=catalog):
            self.app.drive_root=mirror
            status,raw,_,_=self.call("/api/v1/effects/manifest")
            self.assertEqual(status,200)
            family=json.loads(raw)["families"][0]
            self.assertEqual(family["gif"]["sha256"],catalog[1]["sha256"])
            self.assertEqual(family["gif"]["frame_count"],2)
            self.assertIn("sujeta a RB04/RB06",family["runtime_state"])
            self.assertEqual(len(family["gif"]["frame_urls"]),2)
            # Reconciliation can retain any of these assets as private-local.
            for item in catalog:
                item["source"] = "local"
            status,raw,_,_=self.call("/api/v1/effects/manifest")
            self.assertEqual(status,200)
            self.assertEqual(json.loads(raw)["families"][0]["gif"]["sha256"],catalog[1]["sha256"])

    def test_retained_local_mirror_asset_remains_openable_in_studio(self):
        rel = "design/ux/RB_WATCH_DIALOGUE_MAELA_REFERENCE_APPROVED_v001.png"
        target = self.data / "drive-mirror" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = b"private-local-review-source"
        target.write_bytes(payload)
        resolved = self.app.resource_path({"source": "local", "source_path": rel})
        self.assertEqual(resolved, target)

        asset_id = hashlib.sha256(f"drive\0{rel}".encode()).hexdigest()
        item = {"id": asset_id, "source": "local", "source_path": rel,
                "sha256": hashlib.sha256(payload).hexdigest(), "size_bytes": len(payload),
                "extension": ".png", "mime": "image/png", "resource_type": "image",
                "width_px": 941, "height_px": 1672, "frame_count": 1}
        catalog = self.app.catalog()
        catalog["assets"].append(item)
        self.app.catalog_cache = catalog
        self.app.catalog_mtime_ns = self.app.catalog_path.stat().st_mtime_ns
        status, raw, content_type, _ = self.call(f"/api/v1/assets/{asset_id}/file")
        self.assertEqual(status, 200)
        self.assertEqual(raw, payload)
        self.assertEqual(content_type, "image/png")

    def test_g01_depth_binding_exposes_only_all_seven_sha_verified_artifacts(self):
        mirror=self.data/"g01-depth-mirror";binding=json.loads((ROOT/"design/effects/g01-depth-binding-v003.json").read_text())
        catalog=[]
        for artifact in binding["artifacts"]:
            rel=f"design/effects/test-depth/{artifact['artifact_id']}{Path(artifact['path']).suffix}"
            target=mirror/rel;target.parent.mkdir(parents=True,exist_ok=True)
            raw=f"verified-{artifact['artifact_id']}".encode();target.write_bytes(raw)
            artifact["path"]=rel;artifact["bytes"]=len(raw);artifact["sha256"]=hashlib.sha256(raw).hexdigest()
            catalog.append({"id":hashlib.sha256(rel.encode()).hexdigest(),"source":"drive","source_path":rel,
                            "sha256":artifact["sha256"],"version":"catalog-r1","label":artifact["artifact_id"]})
        path=self.data/"g01-depth-binding.json";path.write_text(json.dumps(binding))
        self.app.g01_depth_binding_path=path;self.app.drive_root=mirror
        with patch.object(self.app,"assets",return_value=catalog):
            result=self.app.g01_depth_manifest()
            self.assertEqual(result["state"],"candidate_verified")
            self.assertEqual(result["verified_count"],7)
            self.assertEqual(result["artifacts"]["front"]["decision_revision"],"catalog-r1")
            self.assertEqual(self.app.g01_depth_asset_path("front")[0].read_bytes(),b"verified-front")
            (mirror/binding["artifacts"][0]["path"]).write_bytes(b"changed")
            self.assertIsNone(self.app.g01_depth_asset_path(binding["artifacts"][0]["artifact_id"]))

    def test_real_resource_bytes_are_served_by_sha_and_outside_repo(self):
        asset=self.assets[2]
        status,raw,content_type,_=self.call(f"/api/v1/assets/{asset['id']}/file")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),asset["sha256"])
        self.assertEqual(content_type,"image/png")
        listing=json.loads(self.call("/api/v1/assets")[1])["assets"]
        self.assertEqual(len(listing),7)

    def test_character_review_can_serve_a_hash_pinned_private_candidate(self):
        source = ROOT / "docs/evidence/review-center-identity-pending-390x844.png"
        raw = source.read_bytes()
        relative = "mvp-assets/tovan-portrait-v002/test-candidate.png"
        target = self.data / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        dimensions = [int.from_bytes(raw[16:20], "big"), int.from_bytes(raw[20:24], "big")]
        manifest_path = self.data / "character-review.json"
        manifest_path.write_text(json.dumps({
            "schema": "rb11-character-review-sprite-first-v001",
            "characters": [{"key": "tovan", "name": "Tovan", "assets": ["private-candidate"]}],
            "assets": {"private-candidate": {
                "id": "rb11:portrait:test-private-candidate", "label": "Test candidate",
                "path": relative, "sha256": digest, "bytes": len(raw),
                "dimensions": dimensions, "format": "PNG", "kind": "portrait_expression_candidate",
                "status": "candidate_pending_owner_review", "revision": "v002",
                "visual_lock": "NOT_VERIFIED", "approval": "not_integrated"
            }}
        }), encoding="utf-8")
        self.app.character_review_manifest_path = manifest_path
        manifest = self.app.character_review_manifest()
        candidate = manifest["assets"]["private-candidate"]
        self.assertTrue(candidate["available"])
        self.assertEqual(candidate["sha256"], digest)
        self.assertTrue(candidate["url"].endswith("/api/v1/game-assets/character-review-private-candidate"))
        status, body, content_type, _ = self.call(candidate["url"].removeprefix("/studio"))
        self.assertEqual(status, 200)
        self.assertEqual(content_type, "image/png")
        self.assertEqual(hashlib.sha256(body).hexdigest(), digest)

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

    def test_correction_requests_persist_and_export_separately(self):
        asset=self.assets[2]
        status,_,_,_=self.call("/api/v1/corrections",method="POST",
                               body={"asset_id":asset["id"],"artifact_revision":asset["version"],
                                     "artifact_sha256":asset["sha256"],"value":"Revisar la escala junto al borde."})
        self.assertEqual(status,201)
        events=json.loads(self.call(f"/api/v1/reviews?asset_id={asset['id']}")[1])["events"]
        self.assertEqual(events[0]["kind"],"correction_request")
        export=json.loads(self.call("/api/v1/reviews/export.json")[1])
        self.assertFalse(export["project_approval"])
        self.assertEqual(export["correction_requests"][0]["asset_id"],asset["id"])

    def test_portal_decision_requires_scope_evidence_confirmation_and_exact_hash(self):
        asset=self.assets[2]
        body={"asset_id":asset["id"],"artifact_revision":asset["version"],
              "artifact_sha256":asset["sha256"],"decision":"approved",
              "scope":"art","justification":"Apruebo únicamente la referencia visual revisada.",
              "evidence_reference":"PR #38 · manifiesto", "confirmed":False}
        self.assertEqual(self.call("/api/v1/decisions",method="POST",body=body)[0],400)
        body["confirmed"]=True;body["artifact_sha256"]="0"*64
        self.assertEqual(self.call("/api/v1/decisions",method="POST",body=body)[0],400)
        body["artifact_sha256"]=asset["sha256"]
        status,raw,_,_=self.call("/api/v1/decisions",method="POST",body=body)
        self.assertEqual(status,201);self.assertFalse(json.loads(raw)["project_approval_changed"])
        exported=json.loads(self.call("/api/v1/reviews/export.json")[1])["owner_decisions"][0]
        self.assertEqual(exported["artifact_sha256"],asset["sha256"])
        self.assertNotIn("principal",exported)

    def test_art_approval_is_exact_revision_hash_and_not_inherited(self):
        asset=self.assets[2]
        body={"asset_id":asset["id"],"artifact_revision":"wrong revision",
              "artifact_sha256":asset["sha256"],"decision":"approved","scope":"art",
              "justification":"Aprobación de revisión exacta.","evidence_reference":"Studio gallery",
              "confirmed":True}
        self.assertEqual(self.call("/api/v1/decisions",method="POST",body=body)[0],400)
        body["artifact_revision"]=asset["version"]
        self.assertEqual(self.call("/api/v1/decisions",method="POST",body=body)[0],201)
        listing=json.loads(self.call("/api/v1/assets")[1])["assets"]
        self.assertEqual(next(x for x in listing if x["id"]==asset["id"])["owner_art_decision"],"approved")
        catalog=json.loads((self.package/"catalog.json").read_text())
        next(x for x in catalog["assets"] if x["id"]==asset["id"])["version"]="next-review"
        (self.package/"catalog.json").write_text(json.dumps(catalog))
        listing=json.loads(self.call("/api/v1/assets")[1])["assets"]
        changed=next(x for x in listing if x["id"]==asset["id"])
        self.assertIsNone(changed["owner_art_decision"])
        self.assertFalse(changed["owner_correction_pending"])

    def test_portal_status_does_not_carry_to_a_new_artifact_hash(self):
        asset=self.assets[0]
        self.assertEqual(self.call("/api/v1/reviews",method="POST",body={"asset_id":asset["id"],"kind":"status","value":"Pendiente"})[0],201)
        self.assertEqual(self.app.effective_status(asset),"Pendiente")
        catalog=json.loads(self.app.catalog_path.read_text())
        catalog["assets"][0]["sha256"]="f"*64
        self.app.catalog_path.write_text(json.dumps(catalog))
        os.utime(self.app.catalog_path,None)
        changed=self.app.asset(asset["id"])
        self.assertEqual(self.app.effective_status(changed),asset["status"])

    def test_write_requires_same_origin_and_rejects_unknown_states(self):
        asset=self.assets[0]
        body={"asset_id":asset["id"],"kind":"status","value":"Canon"}
        self.assertEqual(self.call("/api/v1/reviews",method="POST",body=body,origin=False)[0],403)
        body["value"]="Aprobado"
        self.assertEqual(self.call("/api/v1/reviews",method="POST",body=body)[0],400)
        body["value"]="Pendiente"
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

    def test_a20_battle_routes_persist_resume_and_reject_changed_replay(self):
        status,raw,_,_=self.call("/api/v1/battle/start",method="POST",body={})
        self.assertEqual(status,201)
        started=json.loads(raw);session=started["session_id"]
        self.assertEqual(started["result"]["snapshot"]["experience"],"a20_battle_lab")
        self.assertFalse(started["result"]["snapshot"]["campaign_write"])

        status,raw,_,_=self.call(f"/api/v1/battle/sessions/{session}/act",method="POST",
                                 body={"action":"G01","expected_revision":0})
        self.assertEqual(status,200)
        committed=json.loads(raw)["result"]
        self.assertIn("commit_ok",committed["trace"])
        self.assertTrue(committed["event"]["storage_receipt_valid"])
        self.assertIn("VFX_G01",committed["event"]["effect_cues"])
        self.assertEqual(committed["snapshot"]["reserve"],2)

        status,raw,_,_=self.call(f"/api/v1/battle/sessions/{session}")
        self.assertEqual(status,200)
        resumed=json.loads(raw)["result"]
        self.assertEqual(resumed["snapshot"],committed["snapshot"])
        self.assertEqual(resumed["presentation"]["body_cues"],[])
        self.assertEqual(resumed["presentation"]["effect_cues"],[])

        status,raw,_,_=self.call(f"/api/v1/battle/sessions/{session}/act",method="POST",
                                 body={"action":"G01","expected_revision":0})
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["result"]["status"],"replay")
        status,_,_,_=self.call(f"/api/v1/battle/sessions/{session}/act",method="POST",
                               body={"action":"ATTACK","expected_revision":0})
        self.assertEqual(status,409)

    def test_a20_full_quest_routes_keep_story_and_combat_in_one_session(self):
        status,raw,_,_=self.call("/api/v1/a20/quest/text")
        self.assertEqual(status,200)
        payload=json.loads(raw);story=payload["scenes"]
        self.assertIn("A20.S01",story);self.assertIn("A20.S09D",story);self.assertIn("A20.END",story)
        self.assertNotIn("Control", " ".join(story.values()))
        self.assertNotRegex("\n".join(story.values()), r"(?m)^\s*[ABC]\. ")
        self.assertNotIn("Si Fen está en cobertura", " ".join(story.values()))
        focus=payload["dialogue_cues"]["narrative_focus_212"]
        self.assertEqual(len(focus["a20_cues"]),12)
        self.assertEqual(len(focus["a01_cues"]),19)
        self.assertEqual(len(focus["owner_followup_65_69"]["a01_object_cues"]),12)
        self.assertEqual(len(payload["dialogue_cues"]["owner_followup_65_69"]["a01_object_cues"]),12)

        status,raw,_,_=self.call("/api/v1/a20/quest/start",method="POST",body={})
        self.assertEqual(status,201)
        started=json.loads(raw);session=started["session_id"]
        self.assertEqual(started["result"]["snapshot"]["experience"],"a20_full_quest")
        self.assertEqual(started["result"]["snapshot"]["scene_id"],"A20.S01")
        self.assertFalse(started["result"]["snapshot"]["campaign_write"])

        status,raw,_,_=self.call(f"/api/v1/a20/quest/sessions/{session}/act",method="POST",
                                 body={"action":"enter_gallery","expected_revision":0})
        self.assertEqual(status,200)
        committed=json.loads(raw)["result"]
        self.assertEqual(committed["snapshot"]["scene_id"],"A20.S02")
        self.assertTrue(committed["event"]["storage_receipt_valid"])

        status,raw,_,_=self.call(f"/api/v1/a20/quest/sessions/{session}")
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["result"]["snapshot"],committed["snapshot"])

        status,raw,_,_=self.call(f"/api/v1/a20/quest/sessions/{session}/act",method="POST",
                                 body={"action":"enter_gallery","expected_revision":0})
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["result"]["status"],"replay")
        status,_,_,_=self.call(f"/api/v1/a20/quest/sessions/{session}/act",method="POST",
                               body={"action":"advance_camera","expected_revision":0})
        self.assertEqual(status,409)

        def act(action, revision):
            code, body, _, _ = self.call(f"/api/v1/a20/quest/sessions/{session}/act",method="POST",
                                         body={"action":action,"expected_revision":revision})
            self.assertEqual(code,200,body.decode())
            result=json.loads(body)["result"]
            self.assertIn(result["status"],["ok","replay"])
            self.assertTrue(result["event"]["storage_receipt_valid"])
            self.assertFalse(result["event"]["campaign_write"])
            return result

        # Keep all authored beats in the same session and exercise the actual
        # guide power before the optional, separately persisted Fen rescue.
        act("examine_mark",1)
        act("respond_fen",2)
        act("advance_camera",3)
        act("engage",4)
        phases=[]
        for revision, action in enumerate(("ATTACK","ATTACK","G01","HEAL","ATTACK"),5):
            encounter=act(action,revision)
            phases.append(encounter["event"]["battle_event"]["scene_id"])
            if action == "G01":
                self.assertTrue(encounter["event"]["battle_event"]["barrier_applied"])
                self.assertIn("VFX_G01",encounter["event"]["effect_cues"])
                self.assertEqual(encounter["snapshot"]["reserve"],2)
            if action == "HEAL":
                self.assertEqual(encounter["event"]["battle_event"]["healing_applied"],15)
                self.assertIn("VFX_HEAL",encounter["event"]["effect_cues"])
                self.assertEqual(encounter["snapshot"]["reserve"],0)
        self.assertEqual(phases,["A20.S04","A20.S05","A20.S06","A20.S07","A20.S08"])
        self.assertEqual(encounter["snapshot"]["stage"],"RESCUE")
        rescued=act("rescue_fen",10)
        self.assertEqual(rescued["snapshot"]["fen_status"],"safe")
        epilogue=act("return_entry",11)
        self.assertEqual(epilogue["snapshot"]["scene_id"],"A20.END")
        finished=act("close_epilogue",12)
        self.assertTrue(finished["snapshot"]["finished"])

    def test_mvp_common_state_persists_once_replays_and_rejects_changed_choice(self):
        status,raw,_,_=self.call("/api/v1/mvp/start",method="POST",body={})
        self.assertEqual(status,201)
        first=json.loads(raw);sid=first["session_id"];initial=first["result"]
        self.assertEqual(initial["snapshot"]["fixture_id"],"MVP01")
        self.assertEqual(initial["snapshot"]["mode"],"mvp01")
        self.assertEqual(initial["snapshot"]["node"],"E")
        self.assertEqual(initial["snapshot"]["stage"],"ROUTE")
        self.assertIsNone(initial["event"])
        self.assertIn("readback_ok",initial["trace"])
        self.assertEqual(initial["presentation"]["choices"],[])
        expected=[("E","U"),("U","G"),("G","C")]
        for revision,(before,after) in enumerate(expected,1):
            status,raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid}/advance",method="POST",
                                     body={"expected_revision":revision-1})
            self.assertEqual(status,200)
            transition=json.loads(raw)["result"]
            self.assertEqual(transition["snapshot"]["node"],after)
            self.assertEqual(transition["event"]["node_before"],before)
            self.assertEqual(transition["event"]["node_after"],after)
            self.assertEqual(transition["snapshot"]["revision"],revision)
            self.assertTrue(transition["event"]["persisted"])
            self.assertTrue(transition["event"]["storage_receipt_valid"])
            replay_status,replay_raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid}/advance",method="POST",
                                                   body={"expected_revision":revision-1})
            replay=json.loads(replay_raw)["result"]
            self.assertEqual(replay_status,200)
            self.assertEqual(replay["status"],"replay")
            self.assertEqual(replay["snapshot"]["revision"],revision)
            self.assertEqual(replay["presentation"]["played_cues"],[])
        status,raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid}/announce",method="POST",body={})
        self.assertEqual(status,200)
        announced=json.loads(raw)["result"]
        self.assertEqual(announced["snapshot"]["node"],"C")
        self.assertEqual(announced["snapshot"]["stage"],"PRE_DECISION")
        self.assertIsNone(announced["event"])
        self.assertEqual(announced["presentation"]["choices"],["A","B","O"])
        status,raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid}/submit",method="POST",body={"intervention":"A"})
        self.assertEqual(status,200);a=json.loads(raw)["result"]
        self.assertEqual(a["event"]["resolved_action"],"evade")
        self.assertEqual(a["presentation"]["boundary"],"TECH_CHECKPOINT")
        self.assertTrue(a["event"]["persisted"]);self.assertTrue(a["event"]["storage_receipt_valid"])
        self.assertFalse(a["event"]["campaign_write"])
        db=self.app.bridge.database_for(sid)
        def counts():
            with sqlite3.connect(db) as conn:
                return conn.execute("SELECT (SELECT COUNT(*) FROM encounters),(SELECT COUNT(*) FROM events)").fetchone()
        self.assertEqual(counts(),(1,4))
        status,raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid}/submit",method="POST",body={"intervention":"A"})
        self.assertEqual(status,200);replay=json.loads(raw)["result"]
        self.assertEqual(replay["status"],"replay");self.assertEqual(replay["event"],a["event"])
        self.assertEqual(counts(),(1,4))
        status,raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid}/submit",method="POST",body={"intervention":"B"})
        self.assertEqual(status,409);self.assertEqual(counts(),(1,4))
        status,raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid}")
        reopened=json.loads(raw)["result"]
        self.assertEqual(status,200);self.assertEqual(reopened["event"],a["event"])
        self.assertEqual(reopened["status"],"replay")
        status,raw,_,_=self.call("/api/v1/mvp/start",method="POST",body={})
        sid_b=json.loads(raw)["session_id"]
        for revision in range(3):
            status,_,_,_=self.call(f"/api/v1/mvp/sessions/{sid_b}/advance",method="POST",
                                   body={"expected_revision":revision})
            self.assertEqual(status,200)
        status,_,_,_=self.call(f"/api/v1/mvp/sessions/{sid_b}/announce",method="POST",body={})
        self.assertEqual(status,200)
        status,raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid_b}/submit",method="POST",body={"intervention":"B"})
        b=json.loads(raw)["result"]
        self.assertEqual(status,200)
        self.assertEqual(b["snapshot"]["encounter_id"],a["snapshot"]["encounter_id"])
        self.assertEqual(b["event"]["resolved_action"],"defend")
        self.assertNotEqual(b["event"]["resolved_action"],a["event"]["resolved_action"])
        self.assertEqual(b["event"]["scores"],{"evade":1,"defend":4})
        status,raw,_,_=self.call("/api/v1/mvp/start",method="POST",body={})
        sid_o=json.loads(raw)["session_id"]
        for revision in range(3):
            status,_,_,_=self.call(f"/api/v1/mvp/sessions/{sid_o}/advance",method="POST",
                                   body={"expected_revision":revision})
            self.assertEqual(status,200)
        status,_,_,_=self.call(f"/api/v1/mvp/sessions/{sid_o}/announce",method="POST",body={})
        self.assertEqual(status,200)
        status,raw,_,_=self.call(f"/api/v1/mvp/sessions/{sid_o}/submit",method="POST",body={"intervention":"O"})
        observed=json.loads(raw)["result"]["event"]
        self.assertEqual(status,200)
        self.assertEqual(observed["scores"],{"evade":1,"defend":2})
        self.assertEqual(observed["resolved_action"],"defend")  # O has no bonus; stable base score

    def test_mvp_rejects_non_string_choices_and_keeps_startup_unambiguous(self):
        status,raw,_,_=self.call("/api/v1/mvp/start",method="POST",body={})
        sid=json.loads(raw)["session_id"]
        for value in ([],{},None,True):
            with self.subTest(value=value):
                status,_,_,_=self.call(f"/api/v1/mvp/sessions/{sid}/submit",method="POST",body={"intervention":value})
                self.assertEqual(status,400)
        self.assertEqual(self.call("/api/v1/simulator/start",method="POST",body={"fixture":[]})[0],400)


class ImportSafetyTests(unittest.TestCase):
    def test_archive_paths_reject_parent_traversal_and_absolute_names(self):
        for name in ("../escape", "/absolute", "assets/../../x", "assets\\bad"):
            with self.subTest(name=name),self.assertRaises(PackageError):
                safe_member_name(name)

    def test_drive_sync_rejects_path_traversal(self):
        for name in ("../escape", "/absolute", "folder/../../escape", "folder\\escape"):
            with self.subTest(name=name),self.assertRaises(ValueError):
                safe_remote_path(name)
        self.assertEqual(safe_remote_path("design/characters/tovan.png"),"design/characters/tovan.png")

    def test_catalog_builder_emits_schema_v001_and_verified_artifact_hashes(self):
        with tempfile.TemporaryDirectory(prefix="nexus-studio-catalog-") as temp:
            root=Path(temp);repo=root/"repo";drive=root/"drive";out=root/"out"
            repo.mkdir();drive.mkdir();(repo/"docs").mkdir()
            (repo/"docs"/"reference.md").write_text("A real project document.")
            (drive/"unclassified.png").write_bytes(b"real-byte-fixture")
            subprocess.run(["git","-C",str(repo),"init","-q"],check=True)
            subprocess.run(["git","-C",str(repo),"add","docs/reference.md"],check=True)
            subprocess.run(["git","-C",str(repo),"-c","user.name=RB11 test","-c","user.email=rb11@example.invalid","commit","-qm","fixture"],check=True)
            summary=build_catalog(argparse.Namespace(repo=repo,drive_mirror=drive,output=out/"catalog.json",
                thumbnails=out/"thumbs",package_catalog=None,package_root=None,generate_thumbnails=False))
            catalog=json.loads((out/"catalog.json").read_text())
            delivery=json.loads((out/"delivery-index.json").read_text())
            self.assertEqual(summary["total_records"],2)
            self.assertEqual(delivery["schema"],"nexus-studio-delivery-v001")
            self.assertEqual(len(delivery["records"]),2)
            asset=next(r["artifacts"][0] for r in delivery["records"] if r["artifacts"][0]["store"]=="drive")
            self.assertEqual(asset["integrity"],"verified")
            self.assertEqual(asset["sha256"],hashlib.sha256(b"real-byte-fixture").hexdigest())
            self.assertEqual(catalog["summary"]["by_source"],{"drive":1,"github":1})

    def test_review_schema_migration_keeps_consistent_backup(self):
        with tempfile.TemporaryDirectory(prefix="nexus-studio-migrate-") as temp:
            data=Path(temp);write_fixture_package(data);state=data/"state";state.mkdir()
            db=sqlite3.connect(state/"studio.sqlite3")
            db.executescript("""
                CREATE TABLE review_events(id INTEGER PRIMARY KEY,asset_id TEXT NOT NULL,kind TEXT NOT NULL,value TEXT NOT NULL,principal TEXT NOT NULL,created_at TEXT NOT NULL);
                CREATE TABLE correction_requests(id INTEGER PRIMARY KEY,asset_id TEXT NOT NULL,value TEXT NOT NULL,principal TEXT NOT NULL,created_at TEXT NOT NULL);
            """);db.commit();db.close()
            StudioApplication(data,base_path="/studio",allowed_users={OWNER})
            columns={row[1] for row in sqlite3.connect(state/"studio.sqlite3").execute("PRAGMA table_info(review_events)")}
            self.assertIn("artifact_sha256",columns)
            self.assertEqual(len(list(state.glob("studio.sqlite3.pre-metadata-*.bak"))),1)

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
            self.assertEqual(manifest["layout_spec"]["source_commit"],"2cb21cde272f4488a64d029d37f9f538b10eff10")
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
