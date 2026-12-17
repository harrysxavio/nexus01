#!/usr/bin/env python3
"""Incrementally refresh the private NEXUS catalogue from read-only sources."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from build_catalog import build


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def md5_file(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def safe_remote_path(raw: str) -> str:
    path = PurePosixPath(raw)
    if not raw or path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise ValueError("remote inventory contains an unsafe path")
    if "\\" in raw or "\x00" in raw:
        raise ValueError("remote inventory contains an unsafe path")
    return path.as_posix()


def run(args: argparse.Namespace) -> dict:
    state_dir = args.data_dir.resolve()
    state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    state_path = state_dir / "sync-status.json"
    lock_path = state_dir / "sync.lock"
    lock = lock_path.open("a+")
    os.chmod(lock_path, 0o600)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise RuntimeError("A catalogue update is already in progress")

    # Queue behind an active publisher without admitting another sync.
    worker = (state_dir / "studio-worker.lock").open("a+")
    fcntl.flock(worker, fcntl.LOCK_EX)
    bounded_env = {**os.environ, "GOMAXPROCS": "1", "GIT_TERMINAL_PROMPT": "0"}
    result = {"started_at": now(), "finished_at": None, "state": "running", "stage": "git_status",
              "drive_detected": None, "drive_copied": 0, "drive_verified": 0,
              "drive_divergent": 0, "drive_local_unlisted": 0,
              "github_commit": None, "catalog_records": None,
              "message": "Actualización incremental en ejecución."}
    last_publish = 0.0

    def publish_progress(*, force: bool = False) -> None:
        """Publish a coherent, atomic snapshot; throttle per-file updates."""
        nonlocal last_publish
        clock = time.monotonic()
        if not force and clock - last_publish < 2:
            return
        result["progress_updated_at"] = now()
        result["drive_processed"] = result["drive_verified"] + result["drive_divergent"]
        temp = state_path.with_suffix(".tmp")
        temp.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        os.chmod(temp, 0o600)
        temp.replace(state_path)
        last_publish = clock

    def stage(name: str) -> None:
        result["stage"] = name
        publish_progress(force=True)

    publish_progress(force=True)
    try:
        drive_root = args.drive_mirror.resolve()
        drive_root.mkdir(parents=True, exist_ok=True, mode=0o700)
        source_repo = args.repo.resolve()
        status = subprocess.run(["git", "-C", str(source_repo), "status", "--porcelain"],
                                capture_output=True, text=True, timeout=15, check=True)
        if status.stdout.strip():
            raise RuntimeError("The canonical Git source snapshot has local changes; update stopped safely")
        stage("git_fetch")
        subprocess.run(["git", "-C", str(source_repo), "fetch", "--quiet", "origin", "main"],
                       capture_output=True, text=True, timeout=120, check=True,
                       env=bounded_env)
        stage("git_checkout")
        subprocess.run(["git", "-C", str(source_repo), "checkout", "--quiet", "--detach", "FETCH_HEAD"],
                       capture_output=True, text=True, timeout=60, check=True)
        result["github_commit"] = subprocess.check_output(
            ["git", "-C", str(source_repo), "rev-parse", "HEAD"], text=True, timeout=10).strip()

        stage("drive_inventory")
        remote = subprocess.run(["rclone", "lsjson", args.drive_remote, "--recursive", "--hash", "--files-only",
                                 "--checkers", "1", "--transfers", "1"], capture_output=True,
                                text=True, timeout=300, env=bounded_env, check=True)
        entries = json.loads(remote.stdout)
        by_path = {}
        for entry in entries:
            rel = safe_remote_path(entry.get("Path", ""))
            if rel in by_path:
                raise RuntimeError("Drive inventory contains a repeated path; update stopped safely")
            by_path[rel] = entry
        result["drive_detected"] = len(by_path)
        result["drive_divergent_paths"] = []
        stage("drive_reconciliation")
        for rel, entry in by_path.items():
            target = (drive_root / rel).resolve()
            if not target.is_relative_to(drive_root):
                raise RuntimeError("Drive inventory resolved outside the private mirror")
            if target.exists():
                hashes = entry.get("Hashes") or {}
                expected_md5 = hashes.get("md5")
                if target.is_file() and target.stat().st_size == int(entry.get("Size", -1)) and expected_md5 and md5_file(target) == expected_md5:
                    result["drive_verified"] += 1
                else:
                    result["drive_divergent"] += 1
                    result["drive_divergent_paths"].append(rel)
                publish_progress()
                continue
            target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            if target.exists():
                raise RuntimeError("Drive target appeared during reconciliation; no overwrite attempted")
            temporary = target.with_name(f".{target.name}.rb11-{uuid.uuid4().hex}.part")
            try:
                subprocess.run(["rclone", "copyto", f"{args.drive_remote}/{rel}", str(temporary),
                                "--transfers", "1", "--checkers", "1", "--retries", "1"],
                               capture_output=True, text=True, timeout=180, env=bounded_env, check=True)
            except BaseException:
                temporary.unlink(missing_ok=True)
                raise
            hashes = entry.get("Hashes") or {}
            if (not temporary.is_file() or temporary.stat().st_size != int(entry.get("Size", -1))
                    or not hashes.get("md5") or md5_file(temporary) != hashes["md5"]):
                temporary.unlink(missing_ok=True)
                raise RuntimeError("Copied Drive item failed byte or MD5 verification")
            if target.exists():
                temporary.unlink(missing_ok=True)
                raise RuntimeError("Drive target appeared before atomic install; no overwrite attempted")
            temporary.replace(target)
            os.chmod(target, 0o600)
            result["drive_copied"] += 1
            result["drive_verified"] += 1
            publish_progress()

        local_paths = {p.relative_to(drive_root).as_posix()
                       for p in drive_root.rglob("*") if p.is_file() and not p.is_symlink()}
        result["drive_local_unlisted"] = len(local_paths - set(by_path))
        stage("catalog_build")
        summary = build(argparse.Namespace(repo=source_repo, drive_mirror=drive_root,
                                           output=args.catalog, thumbnails=args.thumbnails,
                                           package_catalog=args.package_catalog,
                                           package_root=args.package_catalog.parent,
                                           generate_thumbnails=True,
                                           remote_paths=set(by_path)))
        # Only a complete sync can supply remote verification for this catalogue.
        stage("receipt_publish")
        receipt_dir = state_dir / "state"
        receipt_dir.mkdir(mode=0o700, exist_ok=True)
        inventory = {"generated_at": summary["generated_at"], "github_commit": summary["github_commit"],
                     "files": {rel: {"bytes": entry["Size"], "md5": (entry.get("Hashes") or {}).get("md5"),
                                     "verified": rel not in result["drive_divergent_paths"]}
                               for rel, entry in by_path.items()}}
        with tempfile.NamedTemporaryFile("w", dir=receipt_dir, delete=False) as output:
            json.dump(inventory, output)
        Path(output.name).replace(receipt_dir / "drive-verification.json")
        result.update(state="complete", stage="complete", finished_at=now(), catalog_records=summary["total_records"],
                      catalog_summary=summary, message="Catálogo actualizado; discrepancias locales preservadas.")
    except subprocess.CalledProcessError as exc:
        result.update(state="failed", finished_at=now(),
                      message=f"Falló la etapa {result['stage']} (código {exc.returncode}).",
                      failure_class="source_command_failed", return_code=exc.returncode)
        # Do not publish stderr, tokens, or remote identifiers. Only classify
        # known OAuth failures so the owner knows when consent is required.
        stderr = exc.stderr if isinstance(exc.stderr, str) else ""
        if result["stage"] in {"drive_inventory", "drive_reconciliation"} and (
                "invalid_grant" in stderr.lower() or "token has been expired or revoked" in stderr.lower()):
            result["failure_class"] = "drive_oauth_reauthorization_required"
            result["message"] = "Google Drive requiere renovar su autorización OAuth de solo lectura."
    except subprocess.TimeoutExpired:
        result.update(state="failed", finished_at=now(),
                      message=f"Tiempo máximo excedido en {result['stage']}.",
                      failure_class="source_timeout")
    except Exception as exc:
        result.update(state="failed", finished_at=now(),
                      message=f"Error en {result['stage']}: {type(exc).__name__}.",
                      failure_class=type(exc).__name__)
    finally:
        try:
            publish_progress(force=True)
        finally:
            worker.close()
            lock.close()
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--drive-remote", default="nexusdrive:RuneBoy")
    parser.add_argument("--drive-mirror", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--thumbnails", type=Path, required=True)
    parser.add_argument("--package-catalog", type=Path, required=True)
    args = parser.parse_args()
    outcome = run(args)
    safe = {k: v for k, v in outcome.items() if k != "drive_divergent_paths"}
    print(json.dumps(safe, ensure_ascii=False))
    if outcome["state"] != "complete":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
