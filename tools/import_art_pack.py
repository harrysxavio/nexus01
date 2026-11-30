"""Importa el ZIP v0.13 sin alterar bytes. Ejecutar desde cualquier directorio."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "design/asset-import-v013.json"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_path", type=Path)
    parser.add_argument("--check", action="store_true", help="Solo verificar; no escribir")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    staged = []
    # Validar el paquete completo antes de escribir; nunca extraer rutas arbitrarias.
    with ZipFile(args.zip_path) as archive:
        for entry in manifest["files"]:
            data = archive.read(entry["source"])
            if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise SystemExit(f"Integridad inválida: {entry['source']}")
            target = (ROOT / entry["destination"]).resolve()
            if not target.is_relative_to(ROOT / "design"):
                raise SystemExit("Ruta fuera de design")
            if target.exists() and target.read_bytes() != data:
                raise SystemExit(f"Conflicto, no sobrescribir: {target}")
            staged.append((entry, target, data))
    if args.check:
        print(f"Verificados {len(staged)} archivos; sin cambios.")
        return
    # Escribir solo después de verificar todas las entradas.
    for entry, target, data in staged:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        entry["status"] = "imported_local_pending_commit"
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Importación local completa. Revisar git status, commit y push. No se ha publicado automáticamente.")

if __name__ == "__main__":
    main()
