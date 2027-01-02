#!/usr/bin/env python3
"""One row per trigger of the 2027-01-02 studio session, with what the camera clip shows.

    python list_triggers.py <session folder> <clip_labels.csv> <output folder>

Reads the kiosk session logs, joins each trigger to its IWR capture by file name
(a rejected trigger by time) and adds the hand label of that capture's camera
clip. Standard library only.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

BLOCKS = [  # start, session, block, IWR firmware, who freezes what
    ("17:13", "171317", "normal", "1.0.6", "IWR self-trigger freezes the OPS"),
    ("17:39", "173927", "pr531_default", "1.0.6", "OPS trigger freezes the IWR, limits 25/25"),
    ("17:45", "174536", "pr531_mag15", "1.0.6", "OPS trigger freezes the IWR, magnitude 15"),
    ("17:46", "174645", "pr531_50_50", "1.0.6", "OPS trigger freezes the IWR, limits 50/50"),
    ("18:14", "181448", "both_106", "1.0.6", "each radar on its own trigger"),
    ("18:31", "183101", "both_110", "1.1.0", "each radar on its own trigger"),
]
FIELDS = ["time", "session", "block", "iwr_firmware", "trigger", "reason", "shot", "club_saved", "ball_mph", "club_mph",
          "launch_deg", "launch_source", "pi_launch_deg",
          "pi_launch_status", "board_launch_deg", "board_launch_flags", "impact_after_ops_trigger_ms", "iwr_capture", "clip_label", "clip_note", "iwr_near_miss"]


def seconds(hhmmss: str) -> int:
    return int(hhmmss[:2]) * 3600 + int(hhmmss[2:4]) * 60 + int(hhmmss[4:6])


def dump_key(name: str) -> str:
    """iwr6843_20270102_181742_381_002.l3dump -> 181742"""
    return name.split("_")[2]


def find_key(value, name: str):
    """First value stored under ``name`` anywhere inside a log entry."""
    if isinstance(value, dict):
        if name in value:
            return value[name]
        value = list(value.values())
    if isinstance(value, list):
        for item in value:
            found = find_key(item, name)
            if found is not None:
                return found
    return None


def near_miss(record: dict) -> str:
    why = record.get("range_why") if record.get("rule") == "range" else record.get("leave_why")
    return f"{record.get('rule')}/{why}, {record.get('club_points')} club points, {record.get('age_ms'):.0f} ms before the read"


def rows_of(folder: Path, labels: dict[str, dict]) -> list[dict]:
    dumps = sorted(p.name for p in (folder / "iwr6843").glob("*.l3dump"))
    rows: list[dict] = []
    boards: dict[tuple, dict] = {}
    for _, sid, block, firmware, _ in BLOCKS:
        path = folder / f"session_20270102_{sid}_studio.jsonl"
        events = [json.loads(line) for line in path.open(encoding="utf-8")]
        mine: list[dict] = []
        impacts: dict[int, float] = {}
        for e in events:
            clock = datetime.fromisoformat(e["ts"]).strftime("%H:%M:%S")
            kind = e["type"]
            board = find_key(e, "vertical_launch") if kind == "shot_detected" else None
            if isinstance(board, dict):
                boards[sid, e.get("shot_number")] = board
            if kind == "trigger_event":
                mine.append(dict.fromkeys(FIELDS, "") | {
                    "time": clock, "session": sid, "block": block, "iwr_firmware": firmware,
                    "trigger": "accepted" if e["accepted"] else "rejected", "reason": e["reason"]})
            elif kind == "iwr6843_capture" and mine:
                row = next((r for r in mine if r["trigger"] == "accepted" and r["shot"] == ""), mine[-1])
                row["shot"] = e.get("shot_number")
                row["iwr_capture"] = Path(e["capture_path"]).name if e.get("capture_path") else ""
                pi = e.get("measurement") or {}
                if pi.get("launch_angle_deg") is not None:
                    row["pi_launch_deg"] = round(pi["launch_angle_deg"], 1)
                row["pi_launch_status"] = pi.get("status") or ""
            elif kind == "rolling_buffer_capture" and e.get("impact_source") == "ops_transition":
                impacts[e.get("shot_number")] = round(e["impact_offset_from_trigger_ms"], 1)
            elif kind == "iwr6843_near_miss" and e.get("source") == "shot" and mine:
                row = next((r for r in mine if r["shot"] == e.get("shot_number")), mine[-1])
                if e.get("records"):
                    row["iwr_near_miss"] = near_miss(e["records"][0])
            elif kind == "shot_detected":
                row = next((r for r in mine if r["shot"] == e.get("shot_number")), None)
                if row is None:
                    continue
                launch = e.get("launch_angle_vertical")
                row.update({
                    "club_saved": e["club"], "ball_mph": round(e["ball_speed_mph"], 1),
                    "club_mph": round(e["club_speed_mph"], 1) if e.get("club_speed_mph") else "",
                    "launch_deg": round(launch, 1) if launch is not None else "",
                    "launch_source": e.get("angle_source") or ""})
        for row in mine:
            row["impact_after_ops_trigger_ms"] = impacts.get(row["shot"], "")
            board = boards.get((sid, row["shot"]), {})
            if board.get("value") is not None:
                row["board_launch_deg"] = round(board["value"], 1)
                row["board_launch_flags"] = " ".join(k for k in ("implausible", "fallback") if board.get(k))
        used = {r["iwr_capture"] for r in mine}
        for row in mine:  # a rejected trigger's capture, by time
            if row["iwr_capture"] or block.startswith("both"):
                continue
            at = seconds(row["time"].replace(":", ""))
            free = [d for d in dumps if d not in used and 0 <= at - seconds(dump_key(d)) <= 12]
            if free:
                row["iwr_capture"] = free[-1]
                used.add(free[-1])
        for row in mine:
            if row["iwr_capture"]:
                label = labels.get(dump_key(row["iwr_capture"]), {})
                row["clip_label"], row["clip_note"] = label.get("label", ""), label.get("note", "")
            elif row["trigger"] == "accepted":
                row["clip_label"] = "no_clip"
        rows += mine
    return rows


def main() -> int:
    folder, labels_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    labels = {r["clip"]: r for r in csv.DictReader(labels_path.open(encoding="utf-8"))}
    rows = rows_of(folder, labels)
    out.mkdir(exist_ok=True)
    with (out / "triggers_2027-01-02.csv").open("w", newline="\n", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    lines = []
    for start, sid, block, firmware, what in BLOCKS:
        mine = [r for r in rows if r["block"] == block]
        lines += [f"{start} {block} ({sid}): firmware {firmware}, {what}",
                  f"  triggers: {dict(Counter(r['trigger'] for r in mine))}",
                  f"  rejected: {dict(Counter(r['reason'] for r in mine if r['trigger'] == 'rejected'))}",
                  f"  accepted, by clip: {dict(Counter(r['clip_label'] for r in mine if r['trigger'] == 'accepted'))}",
                  f"  rejected, by clip: {dict(Counter(r['clip_label'] for r in mine if r['trigger'] == 'rejected'))}",
                  f"  accepted with an IWR capture: {sum(bool(r['iwr_capture']) for r in mine if r['trigger'] == 'accepted')}",
                  f"  launch angle source, hits only: {dict(Counter(r['launch_source'] for r in mine if r['clip_label'] == 'hit' and r['shot'] != ''))}",
                  f"  hits with an angle the Pi accepted: {sum(r['pi_launch_deg'] != '' for r in mine if r['clip_label'] == 'hit')}"
                  f" of {sum(r['clip_label'] == 'hit' for r in mine)}", ""]
    (out / "summary_2027-01-02.txt").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
