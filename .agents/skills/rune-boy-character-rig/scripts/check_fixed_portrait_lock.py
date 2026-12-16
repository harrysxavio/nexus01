#!/usr/bin/env python3
"""Fail-closed preflight for a localized, fixed-framing portrait edit.
A PASS verifies provenance and protected pixels, never artistic approval.
Not applicable to a new camera view, pose, or lighting change.
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def preflight(source, candidate, state, asset_id, revision, boxes):
    report = {"state": "FAIL", "artistic_approval": "NOT_VERIFIED"}
    source_sha = sha256(source)
    report.update(source_sha256=source_sha, candidate_sha256=sha256(candidate))
    # Require the latest art decision for the exact logical asset and revision.
    matches = [d for d in state.get("owner_decisions", [])
               if d.get("asset_id") == asset_id and d.get("revision") == revision
               and d.get("scope") == "art"]
    latest = max(matches, key=lambda d: (d.get("created_at", ""), d.get("id", 0)), default={})
    if latest.get("decision") != "approved" or latest.get("artifact_sha256") != source_sha:
        return dict(report, reason="source_not_exactly_approved")
    report["source_decision_id"] = latest.get("id")
    with Image.open(source) as original, Image.open(candidate) as edited:
        report.update(source_dimensions=list(original.size), candidate_dimensions=list(edited.size))
        if original.size != edited.size or original.mode != edited.mode or original.mode not in ("RGB", "RGBA"):
            return dict(report, reason="dimensions_or_mode_changed")
        # Boxes use half-open pixel coordinates in the original native master.
        w, h = original.size
        editable = Image.new("L", (w, h))
        draw = ImageDraw.Draw(editable)
        if not boxes:
            return dict(report, reason="missing_edit_scope")
        for x0, y0, x1, y1 in boxes:
            if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
                return dict(report, reason="invalid_edit_scope")
            draw.rectangle((x0, y0, x1 - 1, y1 - 1), fill=255)
        if editable.histogram()[0] == 0:
            return dict(report, reason="no_protected_pixels")
        # Include alpha in the comparison; RGB-only checks can miss transparency drift.
        diff = ImageChops.difference(original, edited)
        changed = diff.getchannel(0)
        for channel in diff.split()[1:]:
            changed = ImageChops.lighter(changed, channel)
        changed = changed.point(lambda p: 255 if p else 0)
        outside = ImageChops.multiply(changed, ImageChops.invert(editable))
        inside = ImageChops.multiply(changed, editable)
        report.update(protected_changed=outside.histogram()[255], editable_changed=inside.histogram()[255], edit_boxes=boxes)
        if report["protected_changed"]:
            return dict(report, reason="protected_pixels_changed")
        if not report["editable_changed"]:
            return dict(report, reason="no_visible_pixel_change")
        return dict(report, state="PASS", reason="technical_preflight_only")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--state", required=True, help="Current authorized studio-state JSON snapshot")
    parser.add_argument("--asset-id", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--box", nargs=4, type=int, action="append", required=True)
    args = parser.parse_args()
    result = preflight(args.source, args.candidate, json.loads(Path(args.state).read_text()), args.asset_id, args.revision, args.box)
    print(json.dumps(result, indent=2))
    return 0 if result["state"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
