#!/usr/bin/env python3
"""Build a private, self-contained Ola 5 visual review package from verified assets."""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import importlib.util
import json
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
ASSET_SPECS = (
    ("t01-review.gif", "T01 review GIF", "image/gif", "candidate_not_approved"),
    ("camera-c.png", "Cámara C", "image/png", "candidate_pending_owner"),
    ("context-v004.png", "CONTEXTO v004 still", "image/png", "diagnostic_candidate_not_approved"),
    ("context-v004.gif", "CONTEXTO v004 GIF", "image/gif", "diagnostic_candidate_not_approved"),
    ("context-v004-overlay.png", "CONTEXTO v004 technical overlay", "image/png", "diagnostic_overlay_not_art"),
    ("k0-dark-light-c-review.png", "K0 dark/light/C review sheet", "image/png", "static_candidate_H01_not_complete"),
    ("k1-k2-defect-regions.png", "K1/K2 defect review sheet", "image/png", "diagnostic_regions_not_paint_masks"),
)
EXPECTED = {
    "t01-review.gif": "ea768c6858ec5f13d8367ee4847b287f839a87cd27407a009b96c1e35ba3e911",
    "camera-c.png": "023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd",
    "k0-dark-light-c-review.png": "2172d9f35cbd822cee12caf2792569f9e6d3fd2277721be9db5422d4a00eaea2",
    "k1-k2-defect-regions.png": "466520a6d379a6992cf4bcda481a62e19b7819277fd90205b703e8529e58aed5",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_adapter():
    path = ROOT / "prototype/runemotion-m01/visual_adapter.py"
    spec = importlib.util.spec_from_file_location("rm09_visual_adapter", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load the shared RM09 CLI bridge")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def capture_replay(bridge_class: Any, folder: Path, fixture: str, intervention: str) -> dict[str, Any]:
    bridge = bridge_class(folder / f"{fixture}-{intervention}.sqlite3")
    adapter = load_adapter().RM09VisualAdapter(bridge)
    announced = adapter.begin(fixture)
    if announced.get("status") != "ok":
        raise RuntimeError(f"fixture announce failed for {fixture}/{intervention}")
    adapter.select(intervention)
    result = adapter.confirm()
    if result.get("status") != "ok" or not result.get("event"):
        raise RuntimeError(f"fixture result failed for {fixture}/{intervention}")
    return {
        "label": intervention,
        "fixture": fixture,
        "capture_source": "RM09 CLI via visual_adapter.CliBridge",
        "announce": announced,
        "result": result,
    }


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def build_html(assets: dict[str, Path], replays: dict[str, Any], manifest_rows: list[dict[str, Any]]) -> str:
    uris = {name: data_uri(path, next(spec[2] for spec in ASSET_SPECS if spec[0] == name))
            for name, path in assets.items()}
    rows = "\n".join(
        f"<tr><td>{html.escape(x['label'])}</td><td>{html.escape(x['status'])}</td>"
        f"<td>{x['bytes']:,}</td><td><code>{x['sha256']}</code></td></tr>" for x in manifest_rows
    )
    replay_json = json.dumps(replays, ensure_ascii=False, separators=(",", ":"))
    replay_json = replay_json.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NEXUS · RuneMotion M0.1 · revisión Ola 5</title>
<style>
:root{{color-scheme:dark;--bg:#101820;--panel:#1c2932;--line:#40535f;--gold:#d2aa4c;--ink:#eff4f6;--muted:#b5c2c8}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,sans-serif}}
main{{max-width:1120px;margin:auto;padding:24px}}h1,h2{{line-height:1.15}}h1{{font-size:1.7rem}}h2{{font-size:1.25rem;margin-top:0}}
.flag{{padding:12px 14px;border:1px solid var(--gold);border-radius:8px;background:#29261b;margin:14px 0 22px}}
.cols{{display:grid;grid-template-columns:minmax(0,410px) minmax(260px,1fr);gap:24px;align-items:start}}
.scene{{position:relative;width:410px;height:502px;max-width:100%;aspect-ratio:410/502;background:#18232a center/100% 100% no-repeat;border:1px solid var(--line);image-rendering:pixelated}}
.hud{{position:absolute;border:2px solid var(--gold);background:rgba(18,26,33,.94);display:grid;place-items:center;text-align:center;padding:4px;font-size:11px}}
.header{{left:24px;top:12px;width:362px;height:34px}}.action{{top:290px;width:175px;height:88px}}.a1{{left:24px}}.a2{{left:211px}}.nav{{left:24px;top:390px;width:362px;height:88px;grid-template-columns:1fr 1fr}}
.panel{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px;margin:18px 0}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:16px}}
.gallery img{{display:block;max-width:100%;height:auto;background:#27343c;border:1px solid var(--line);image-rendering:pixelated}}
.gallery figure{{margin:0}}figcaption{{color:var(--muted);font-size:.9rem;margin-top:8px}}
button{{background:#263844;color:var(--ink);border:1px solid #68808c;border-radius:7px;padding:9px 13px;margin:4px;cursor:pointer}}
button[aria-pressed=true]{{border-color:var(--gold);background:#51421c}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}
table{{width:100%;border-collapse:collapse;font-size:.85rem}}th,td{{border-bottom:1px solid var(--line);padding:8px;text-align:left;vertical-align:top}}code{{overflow-wrap:anywhere;color:#f1cf76}}
.checker{{background:repeating-conic-gradient(#27333a 0 25%,#202a30 0 50%) 50%/18px 18px;padding:12px}}
.review-only{{color:#f3d890}}@media(max-width:760px){{main{{padding:14px}}.cols{{grid-template-columns:1fr}}.scene{{width:min(410px,100%);height:auto;aspect-ratio:410/502}}}}
</style></head><body><main>
<h1>NEXUS · RuneMotion M0.1 · revisión visual Ola 5</h1>
<div class="flag"><strong>Solo revisión offline.</strong> Los controles dibujados representan las áreas de CONTEXTO v004; no envían decisiones. Los botones A/B/O de abajo cambian entre resultados reales ya capturados del CLI, no ejecutan gameplay ni contienen un resolver JavaScript. Hilandera aparece como <strong>K0 estática candidata</strong>; H01 no está terminada.</div>
<section class="cols"><div>
<h2>Composición real · 410×502 · CONTEXTO v004</h2>
<div><button type="button" id="ui-page-1" aria-pressed="true">HUD v004 · página 1 (A/B)</button><button type="button" id="ui-page-2" aria-pressed="false">HUD v004 · página 2 (O)</button></div>
<div class="scene" style="background-image:url('{uris['context-v004.png']}')">
<div class="hud header">AMENAZA HOLD · sin temporizador ni daño automático</div>
<div class="hud action a1"><span id="ui-action-left">A · Esquivar</span></div><div class="hud action a2"><span id="ui-action-right">B · Defender</span></div>
<div class="hud nav"><span id="ui-nav-left">Más opciones</span><span id="ui-nav-right">Confirmar<br>intervención</span></div>
 </div><p class="review-only">T01 es candidato visual. K0 es Hilandera estática candidata; H01 no está terminada. H02 no aparece en esta composición.</p></div>
<div class="panel"><h2>Replays offline capturados del motor</h2>
<p class="review-only">Estas vistas muestran respuestas JSON emitidas por el mismo RM09 CLI/Store. Cambiar de botón solo selecciona una captura; no confirma una nueva intervención.</p>
<div><button type="button" data-replay="A">Replay A · fixture RM09_A</button><button type="button" data-replay="B">Replay B · fixture RM09_B</button><button type="button" data-replay="O">Replay O · observar</button></div>
<pre id="replay-result" aria-live="polite">Elige una captura A/B/O.</pre></div></section>
<section class="panel"><h2>Recursos reales</h2><div class="gallery">
<figure><img src="{uris['t01-review.gif']}" alt="GIF T01 real de seis cuadros"><figcaption>T01 · GIF real, seis cuadros / 2160 ms · candidato no aprobado.</figcaption></figure>
<figure><img src="{uris['camera-c.png']}" alt="Cámara C real, 410 por 502"><figcaption>Cámara C original · candidata pendiente de aprobación del propietario.</figcaption></figure>
<figure><img src="{uris['context-v004.gif']}" alt="Composición CONTEXTO v004 animada"><figcaption>Composición v004 real · T01 candidato con K0 estática; HUD omitido en el GIF fuente.</figcaption></figure>
<figure><img src="{uris['context-v004-overlay.png']}" alt="Overlay técnico de posiciones sobre transparencia"><figcaption>Overlay técnico · reservas/anclas diagnósticas; no es arte ni una máscara aprobada.</figcaption></figure>
<figure><div class="checker"><img src="{uris['k0-dark-light-c-review.png']}" alt="K0 real sobre fondos oscuro, claro y Cámara C"></div><figcaption>K0 real sobre oscuro, claro y C · píxeles dudosos conservados; clasificar con RB05/RB08.</figcaption></figure>
<figure><img src="{uris['k1-k2-defect-regions.png']}" alt="K1 y K2 reales con regiones de defecto anotadas"><figcaption>K1/K2 reales · regiones de búsqueda de defectos, no máscaras de pintura; K2 v003 bloqueada.</figcaption></figure>
</div></section>
<section class="panel"><h2>Manifiesto del paquete</h2><table><thead><tr><th>Recurso</th><th>Estado</th><th>Bytes</th><th>SHA-256</th></tr></thead><tbody>{rows}</tbody></table>
<p>Layout: CONTEXTO v004. Tovan escala 2× ancla (104,274). Hilandera escala 1× ancla (294,246), pivote candidato (112,166). La rasterización real sitúa R2 local (62,159) en (244,239); el overlay/layout v004 conservado aún etiqueta (243,239). RB07 mantiene la corrección de metadato; no se movió ningún actor. Oclusión perceptual y aprobación artística no verificadas.</p></section>
<script id="captured-replays" type="application/json">{replay_json}</script>
<script>
const captures=JSON.parse(document.getElementById('captured-replays').textContent);
function showReplay(key){{const item=captures[key];const event=item.result.event;const view={{capture:item.label,fixture:item.fixture,status:item.result.status,trace:item.result.trace,intervention:event.intervention,resolved_action:event.resolved_action,damage_applied:event.damage_applied,persisted:event.persisted,storage_receipt_valid:event.storage_receipt_valid,boundary:item.result.presentation.boundary,fallback:item.result.presentation.fallback,campaign_write:event.campaign_write}};document.getElementById('replay-result').textContent=JSON.stringify(view,null,2);document.querySelectorAll('[data-replay]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.replay===key)));}}
document.querySelectorAll('[data-replay]').forEach(b=>b.addEventListener('click',()=>showReplay(b.dataset.replay)));
function showUiPage(page){{const second=page===2;document.getElementById('ui-action-left').textContent=second?'O · Observar':'A · Esquivar';document.getElementById('ui-action-right').textContent=second?'Acción no disponible':'B · Defender';document.getElementById('ui-nav-left').textContent=second?'Volver':'Más opciones';document.querySelectorAll('#ui-page-1,#ui-page-2').forEach(b=>b.setAttribute('aria-pressed',String(b.id===`ui-page-${{page}}`)));}}
document.getElementById('ui-page-1').addEventListener('click',()=>showUiPage(1));document.getElementById('ui-page-2').addEventListener('click',()=>showUiPage(2));
</script></main></body></html>'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirror", type=Path, required=True)
    parser.add_argument("--t01-out", type=Path, required=True)
    parser.add_argument("--v004-out", type=Path, required=True)
    parser.add_argument("--hilandera-review", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    package_name = "RB11-Ola5-L1-visual-review-20261209"
    package_dir = args.out / package_name
    zip_path = args.out / f"{package_name}.zip"
    if package_dir.exists() or zip_path.exists():
        raise SystemExit("output already exists; select a fresh --out directory")

    layout = json.loads((ROOT / "design/combat/rb07/runemotion-m01/context-layout-v004.json").read_text())
    source_paths = {
        "t01-review.gif": args.t01_out / "t01-review.gif",
        "camera-c.png": args.mirror / layout["background"]["path"],
        "context-v004.png": args.v004_out / "scene-t01-k0-review-410x502.png",
        "context-v004.gif": args.v004_out / "scene-t01-k0-review-410x502.gif",
        "context-v004-overlay.png": args.v004_out / "scene-t01-k0-overlay-410x502.png",
        "k0-dark-light-c-review.png": args.hilandera_review / "k0-matte-review-dark-light-context.png",
        "k1-k2-defect-regions.png": args.hilandera_review / "k1-k2-search-regions-6x.png",
    }
    package_dir.mkdir(parents=True)
    asset_dir = package_dir / "assets"
    asset_dir.mkdir()
    asset_manifest: list[dict[str, Any]] = []
    embedded: dict[str, Path] = {}
    for filename, label, mime, status in ASSET_SPECS:
        src = source_paths[filename]
        data = src.read_bytes()
        expected = EXPECTED.get(filename)
        digest = sha(data)
        if expected and digest != expected:
            raise SystemExit(f"source hash mismatch for {filename}: {digest}")
        dest = asset_dir / filename
        dest.write_bytes(data)
        im = Image.open(src)
        asset_manifest.append({
            "file": f"assets/{filename}", "label": label, "mime": mime,
            "bytes": len(data), "sha256": digest, "dimensions": list(im.size),
            "frames": getattr(im, "n_frames", 1), "status": status,
        })
        embedded[filename] = src

    adapter_module = load_adapter()
    with tempfile.TemporaryDirectory(prefix="rm09-ola5-replays-") as temp:
        tmp = Path(temp)
        replays = {
            "A": capture_replay(adapter_module.CliBridge, tmp, "RM09_A", "A"),
            "B": capture_replay(adapter_module.CliBridge, tmp, "RM09_B", "B"),
            "O": capture_replay(adapter_module.CliBridge, tmp, "RM09_A", "O"),
        }

    replay_bytes = (json.dumps(replays, ensure_ascii=False, indent=2) + "\n").encode()
    (package_dir / "replays.json").write_bytes(replay_bytes)
    (package_dir / "index.html").write_text(build_html(embedded, replays, asset_manifest), encoding="utf-8")
    readme = """# RB11 · Ola 5 · revisión visual L1

Abra `index.html` directamente en un navegador; no requiere red ni servidor. La página es un visor de revisión, no una interfaz funcional de gameplay. Sus controles v004 son ilustrativos. Los botones de replays seleccionan capturas reales, previamente guardadas por RM09 CLI en bases SQLite fixture-only.

`assets/context-v004.png` es la escena real 410×502 para el adaptador de escritorio. K0 es Hilandera estática candidata; H01 no está terminada. K2 v003 sigue bloqueada y no aparece interpolada.

Para ejecutar la interfaz de escritorio desde el repositorio NEXUS, use el adaptador `prototype/runemotion-m01/visual_adapter.py` con `--scene assets/context-v004.png` y una ruta `--db` local nueva. Requiere Python con Tkinter. Es una demostración fixture-only y no escribe campaña.

Recuperación privada: usar exclusivamente el mecanismo SSH/SFTP existente sobre Tailscale conforme al acceso autorizado del servidor. No contiene una URL pública.
"""
    (package_dir / "README.md").write_text(readme, encoding="utf-8")

    html_path = package_dir / "index.html"
    replay_path = package_dir / "replays.json"
    manifest = {
        "schema": "rb11-ola5-private-visual-review-v001",
        "status": "private_review_not_approval",
        "scene": "A20.S04",
        "layout": {"path": "design/combat/rb07/runemotion-m01/context-layout-v004.json",
                   "sha256": sha((ROOT / "design/combat/rb07/runemotion-m01/context-layout-v004.json").read_bytes()),
                   "canvas": [410, 502]},
        "placements": {"Tovan": {"anchor": [104, 274], "scale": 2},
                       "Hilandera K0": {"anchor": [294, 246], "pivot_candidate": [112, 166], "scale": 1}},
        "R2": {"local": [62, 159], "projected": [244, 239]},
        "layout_annotation_note": "Existing v004 overlay/layout still displays [243,239]; RB07 owns metadata correction to raster-measured [244,239]. No actor was moved.",
        "G01_visible": False,
        "assets": asset_manifest,
        "replays": {"file": "replays.json", "bytes": len(replay_bytes), "sha256": sha(replay_bytes),
                    "source": "RM09 CLI through the visual adapter bridge; no JavaScript resolver"},
        "index": {"file": "index.html", "bytes": html_path.stat().st_size,
                  "sha256": sha(html_path.read_bytes()), "self_contained": True},
        "states": {"T01": "candidate_not_approved", "camera_C": "candidate_pending_owner",
                   "composition": "diagnostic_candidate_not_approved_HUD_omitted",
                   "K0": "static_candidate_H01_not_complete", "K1": "diagnostic_anatomy_pending",
                   "K2": "blocked_repair_required", "H01": "blocked_pending_RB05_RB08",
                   "H02": "blocked_pending_material_correction_and_RB05_RB08"},
        "notes": ["HTML is an offline review page, not functional gameplay UI.",
                  "UI controls are layout overlays; no new art was generated.",
                  "K0 matte candidates remain unmodified.",
                  "No service, port, Drive write, or GitHub binary asset."],
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    (package_dir / "manifest.json").write_bytes(manifest_bytes)

    with zipfile.ZipFile(zip_path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(package_dir.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(package_dir.parent))
    zip_data = zip_path.read_bytes()
    package_info = {
        "name": zip_path.name, "bytes": len(zip_data), "sha256": sha(zip_data),
        "index_html_sha256": sha(html_path.read_bytes()),
        "files": sum(1 for path in package_dir.rglob("*") if path.is_file()),
    }
    (args.out / f"{package_name}.package-info.json").write_text(
        json.dumps(package_info, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(package_info, indent=2))


if __name__ == "__main__":
    main()
