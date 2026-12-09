#!/usr/bin/env python3
"""Install the isolated user unit and owner identity allowlist, without sudo."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


APP_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = APP_DIR.parents[1]
HOME = Path.home()
DATA_DIR = Path(os.environ.get("NEXUS_STUDIO_DATA_DIR", HOME / "nexus/out/nexus-studio")).resolve()
EXPECTED_ROOT = (HOME / "nexus/out").resolve()
UNIT_DIR = HOME / ".config/systemd/user"
UNIT_PATH = UNIT_DIR / "nexus-studio.service"
ENV_PATH = DATA_DIR / "studio.env"
TEMPLATE = APP_DIR / "deploy/nexus-studio.service.template"


def tailscale_login() -> str:
    result = subprocess.run(["/usr/bin/tailscale", "status", "--json"], capture_output=True,
                            text=True, timeout=8, check=True)
    data = json.loads(result.stdout)
    self_user_id = str((data.get("Self") or {}).get("UserID", ""))
    users = data.get("User") or {}
    user = users.get(self_user_id) or users.get(int(self_user_id) if self_user_id.isdigit() else "")
    login = (user or {}).get("LoginName", "").strip()
    if not login or "\n" in login or "\r" in login or "," in login:
        raise RuntimeError("Could not resolve one exact Tailscale owner identity")
    return login


def main() -> None:
    if not DATA_DIR.is_relative_to(EXPECTED_ROOT):
        raise SystemExit("Data directory must stay under the private NEXUS output root")
    if not (DATA_DIR / "package-ola5/catalog.json").is_file():
        raise SystemExit("Import the verified Ola 5 package before installing the service")
    DATA_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(DATA_DIR, 0o700)
    (DATA_DIR / "state").mkdir(mode=0o700, exist_ok=True)
    (DATA_DIR / "simulator/sessions").mkdir(parents=True, mode=0o700, exist_ok=True)
    os.chmod(DATA_DIR / "state", 0o700)
    os.chmod(DATA_DIR / "simulator", 0o700)
    UNIT_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    UNIT_DIR.chmod(0o700)
    login = tailscale_login()
    template = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "__APP_DIR__": str(APP_DIR),
        "__DATA_DIR__": str(DATA_DIR),
        "__PACKAGE_DIR__": str(DATA_DIR / "package-ola5"),
        "__STATE_DIR__": str(DATA_DIR / "state"),
        "__SIMULATOR_DIR__": str(DATA_DIR / "simulator"),
        "__ENV_FILE__": str(ENV_PATH),
    }
    for token, value in replacements.items():
        template = template.replace(token, value)
    if "__" in template:
        raise SystemExit("Unresolved systemd template field")
    if UNIT_PATH.exists():
        backup = UNIT_PATH.with_name(f"nexus-studio.service.backup-{int(time.time())}")
        shutil.copy2(UNIT_PATH, backup)
        os.chmod(backup, 0o600)
    if ENV_PATH.exists():
        backup = ENV_PATH.with_name(f"studio.env.backup-{int(time.time())}")
        shutil.copy2(ENV_PATH, backup)
        os.chmod(backup, 0o600)
    ENV_PATH.write_text(f"NEXUS_STUDIO_ALLOWED_USERS={login}\n", encoding="utf-8")
    os.chmod(ENV_PATH, 0o600)
    UNIT_PATH.write_text(template, encoding="utf-8")
    os.chmod(UNIT_PATH, 0o600)
    print("Installed user service unit and owner identity allowlist; Tailscale Serve was not changed.")
    print("Run systemctl --user daemon-reload && systemctl --user enable --now nexus-studio.service")


if __name__ == "__main__":
    main()
