"""Desktop presentation adapter; all decisions and persistence remain in RM09 CLI."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Sequence


ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "prototype/runemotion-m01/rm09_cli.py"
CHOICES = {"A", "B", "O"}
FIXTURES = {"RM09_A", "RM09_B"}


class AdapterError(RuntimeError):
    """The authoritative local CLI failed or returned an invalid response."""


class CliBridge:
    """Call the one authoritative CLI with argument arrays, never a shell."""

    def __init__(self, database: str | Path, *, cli: str | Path = CLI, timeout: float = 10.0):
        self.database = Path(database).expanduser().resolve()
        self.cli = Path(cli).resolve()
        self.timeout = timeout

    def call(self, command: str, *arguments: str) -> dict[str, Any]:
        if command not in {"init", "announce", "submit", "resume", "skip"}:
            raise ValueError(f"unsupported RM09 command: {command}")
        argv = [sys.executable, str(self.cli), "--db", str(self.database), command, *arguments]
        try:
            completed = subprocess.run(argv, capture_output=True, text=True,
                                       timeout=self.timeout, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise AdapterError(f"RM09 CLI unavailable: {exc.__class__.__name__}") from exc
        lines = [line for line in completed.stdout.splitlines() if line.strip()]
        try:
            value = json.loads(lines[-1])
        except (IndexError, json.JSONDecodeError) as exc:
            raise AdapterError("RM09 CLI returned no valid JSON response") from exc
        if completed.returncode != 0:
            raise AdapterError(f"RM09 CLI exited {completed.returncode}: {completed.stderr.strip()}")
        if not isinstance(value, dict) or "status" not in value:
            raise AdapterError("RM09 CLI response shape is invalid")
        return value


class RM09VisualAdapter:
    """Thin stateful UI adapter. It does not implement the resolver or director."""

    def __init__(self, bridge: CliBridge):
        self.bridge = bridge
        self.fixture: str | None = None
        self.selected: str | None = None
        self.event_id = "visual-e-001"
        self.response: dict[str, Any] | None = None

    def resume(self) -> dict[str, Any]:
        self.response = self.bridge.call("resume", "--asset-mode", "missing")
        snapshot = self.response.get("snapshot") or {}
        self.fixture = snapshot.get("fixture_id")
        return self.response

    def begin(self, fixture: str) -> dict[str, Any]:
        if fixture not in FIXTURES:
            raise ValueError("fixture must be RM09_A or RM09_B")
        created = self.bridge.call("init", "--fixture", fixture)
        if created["status"] not in {"ok", "replay"}:
            self.response = created
            return created
        self.fixture = fixture
        self.selected = None
        self.response = self.bridge.call("announce", "--elapsed-ms", "0")
        return self.response

    def select(self, intervention: str) -> None:
        if intervention not in CHOICES:
            raise ValueError("intervention must be A, B or O")
        self.selected = intervention

    def confirm(self, *, fault: str | None = None) -> dict[str, Any]:
        if not self.fixture or not self.selected:
            raise ValueError("start a fixture and select A, B or O before confirming")
        snapshot = (self.response or {}).get("snapshot") or {}
        revision = int(snapshot.get("revision", 0)) + 1
        args = ["--event-id", self.event_id, "--revision", str(revision),
                "--intervention", self.selected, "--asset-mode", "missing"]
        if fault is not None:
            if fault != "before_commit":
                raise ValueError("only before_commit is available to the integration harness")
            args.extend(("--fault", fault))
        self.response = self.bridge.call("submit", *args)
        return self.response

    def skip_presentation(self) -> dict[str, Any]:
        self.response = self.bridge.call("skip", "--asset-mode", "missing")
        return self.response


def main(argv: Sequence[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, help="private fixture-only SQLite path")
    parser.add_argument("--scene", required=True, type=Path,
                        help="real CONTEXTO v004 410x502 PNG from the private review package")
    parser.add_argument("--fixture", choices=sorted(FIXTURES), default="RM09_A")
    args = parser.parse_args(argv)
    try:
        import tkinter as tk
    except ImportError:
        print("Tkinter is unavailable. Run this adapter on a desktop Python installation with Tk support.",
              file=sys.stderr)
        return 2

    try:
        photo = tk.PhotoImage(file=str(args.scene))
    except tk.TclError as exc:
        print(f"Could not load the supplied scene PNG: {exc}", file=sys.stderr)
        return 2
    if (photo.width(), photo.height()) != (410, 502):
        print("Scene must be the real CONTEXTO v004 410x502 review PNG.", file=sys.stderr)
        return 2

    adapter = RM09VisualAdapter(CliBridge(args.db))
    first = adapter.resume()
    if first.get("status") == "rejected" or not first.get("snapshot"):
        adapter.response = None
        adapter.fixture = None

    root = tk.Tk()
    root.title("RM09 · demo técnica A20.S04")
    root.resizable(False, False)
    canvas = tk.Canvas(root, width=410, height=502, highlightthickness=0)
    canvas.pack()
    canvas.create_image(0, 0, anchor="nw", image=photo)
    # Retain the Tcl image for the life of the window.
    canvas.image = photo  # type: ignore[attr-defined]
    layout = json.loads((ROOT / "design/combat/rb07/runemotion-m01/context-layout-v004.json").read_text())
    left, right = layout["ui"]["action_rects"]
    nav = layout["ui"]["navigation_rect"]
    header = layout["ui"]["header"]
    page = 0

    def draw() -> None:
        canvas.delete("ui")
        canvas.create_rectangle(*header, fill="#121a21", outline="#d2aa4c", width=2, tags="ui")
        fixture = adapter.fixture or args.fixture
        headline = (f"HOLD · {fixture} · sin temporizador ni daño automático"
                    if adapter.fixture else "Demo técnica · elige una fixture para iniciar")
        canvas.create_text(205, 21, text=headline,
                           fill="#fff3d1", font=("TkDefaultFont", 8, "bold"), tags="ui")
        subline = "K0 Hilandera estática candidata · H01 no terminada"
        if response_status := (adapter.response or {}).get("status"):
            if response_status in {"save_error", "conflict", "rejected"}:
                subline = f"{subline} · {response_status} · TECH_CHECKPOINT"
        canvas.create_text(205, 38, text=subline,
                           fill="#fff3d1", font=("TkDefaultFont", 8), tags="ui")
        response = adapter.response or {}
        snapshot = response.get("snapshot") or {}
        event = response.get("event")
        if event:
            canvas.create_rectangle(*left, fill="#15251e", outline="#70c48a", width=2, tags="ui")
            canvas.create_text((left[0]+left[2])//2, (left[1]+left[3])//2,
                               text=f"RESULTADO REAL · {event.get('resolved_action')}\n"
                                    f"Daño: {event.get('damage_applied')} · persistido: {event.get('persisted')}\n"
                                    "Fixture local; sin campaña", fill="#e8fff0", tags="ui")
            canvas.create_rectangle(*right, fill="#212a31", outline="#89a7ba", width=2, tags="ui")
            canvas.create_text((right[0]+right[2])//2, (right[1]+right[3])//2,
                               text=f"Estado: {response.get('status')}\n"
                                    f"Fallback: {response.get('presentation',{}).get('fallback')}\n"
                                    f"Límite: {response.get('presentation',{}).get('boundary') or 'sin transición'}",
                                    fill="#f1f5f7", tags="ui")
            canvas.create_rectangle(*nav, fill="#202d35", outline="#9bb7c5", width=2, tags="ui")
            canvas.create_line(205, nav[1], 205, nav[3], fill="#9bb7c5", tags="ui")
            canvas.create_text(114, 434, text="Reanudar", fill="#ffffff", tags=("ui", "resume"))
            canvas.create_text(300, 434, text="Omitir → TECH_CHECKPOINT", fill="#ffffff", tags=("ui", "skip"))
            canvas.tag_bind("resume", "<Button-1>", lambda _e: on_resume())
            canvas.tag_bind("skip", "<Button-1>", lambda _e: on_skip())
        elif adapter.fixture is None:
            for rect, label, fixture in ((left, "Nueva demo fixture RM09_A", "RM09_A"),
                                         (right, "Nueva demo fixture RM09_B", "RM09_B")):
                canvas.create_rectangle(*rect, fill="#202d35", outline="#d2aa4c", width=2, tags="ui")
                canvas.create_text((rect[0]+rect[2])//2, (rect[1]+rect[3])//2,
                                   text=label, fill="#fff3d1", width=160, tags=("ui", f"start-{fixture}"))
                canvas.tag_bind(f"start-{fixture}", "<Button-1>",
                                lambda _e, f=fixture: on_begin(f))
            canvas.create_rectangle(*nav, fill="#202d35", outline="#9bb7c5", width=2, tags="ui")
            canvas.create_text(205, 434, text="Fixture determinista · solo demo técnica · no escribe campaña",
                               fill="#ffffff", width=330, tags="ui")
        else:
            # A/B page; O is on the second page. G01 is never rendered.
            labels = (("A · ESQUIVAR", "A"), ("B · DEFENDER", "B")) if page == 0 else (("O · OBSERVAR", "O"), ("VOLVER", "BACK"))
            for rect, (label, value) in zip((left, right), labels):
                selected = adapter.selected == value
                canvas.create_rectangle(*rect, fill="#294a3a" if selected else "#202d35",
                                        outline="#7de0a4" if selected else "#d2aa4c", width=3 if selected else 2, tags="ui")
                canvas.create_text((rect[0]+rect[2])//2, (rect[1]+rect[3])//2,
                                   text=label, fill="#ffffff", tags=("ui", f"choice-{value}"))
                canvas.tag_bind(f"choice-{value}", "<Button-1>",
                                lambda _e, v=value: on_choice(v))
            canvas.create_rectangle(*nav, fill="#202d35", outline="#9bb7c5", width=2, tags="ui")
            canvas.create_line(205, nav[1], 205, nav[3], fill="#9bb7c5", tags="ui")
            canvas.create_text(114, 434, text="Más opciones" if page == 0 else "Volver",
                               fill="#ffffff", tags=("ui", "page-nav"))
            canvas.tag_bind("page-nav", "<Button-1>", lambda _e: on_page())
            canvas.create_text(300, 434, text="CONFIRMAR" if adapter.selected else "Selecciona acción",
                               fill="#ffffff" if adapter.selected else "#9aa5aa", tags=("ui", "confirm"))
            canvas.tag_bind("confirm", "<Button-1>", lambda _e: on_confirm())

    def on_begin(fixture: str) -> None:
        adapter.begin(fixture)
        draw()

    def on_choice(value: str) -> None:
        if value == "BACK":
            on_page()
            return
        adapter.select(value)
        draw()

    def on_page() -> None:
        nonlocal page
        page = 1 - page
        draw()

    def on_confirm() -> None:
        if adapter.selected:
            adapter.confirm()
            draw()

    def on_resume() -> None:
        adapter.resume()
        draw()

    def on_skip() -> None:
        adapter.skip_presentation()
        draw()

    def on_key(event: Any) -> None:
        if event.keysym.lower() == "r":
            on_resume()
        elif event.keysym.lower() == "s" and adapter.fixture:
            on_skip()

    root.bind("<Key>", on_key)
    draw()
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
