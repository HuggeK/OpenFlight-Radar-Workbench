"""Offline experiment: the outward (no-ball) line search with one extra condition.

Usage (from a synced checkout of feat/iwr-self-trigger):
    uv run python -I line_experiment.py <session.jsonl> <replay.json> <dump folder> <out.csv>

The board's search (l3_outward.c, mirrored by openflight.iwr6843.outward_line.best_outward_line)
takes the best-scoring line anywhere in the frozen ring. Here the same score is computed for
lines that, traced back, cross the tee bin within TOL frames of the impact the board's own fire
predicted (fire frame + the fire record's offset). Columns: the unconstrained score (must equal
the board's), and the best score and line under each tolerance. Also prints how long each
capture kept the board busy (trigger to the session log's capture entry).
This is an experiment on 17 captures, not a validated rule.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

from openflight.iwr6843.dump import parse_dump
from openflight.iwr6843.dump_viewer import bin_width_m, frame_maps
from openflight.iwr6843.outward_line import OutwardLineCfg, _local_excess  # pylint: disable=protected-access

TOLERANCES = (1.0, 2.0, 3.0)
MPH_PER_MPS = 2.2369362920544


def search(local, bin0, tee, period_s, cfg, impact_frame=None, tol=None):
    n_frames, n_bins = local.shape
    to_bins = period_s / bin_width_m()
    speeds = np.arange(cfg.min_mps * to_bins, cfg.max_mps * to_bins, cfg.step_bins_per_frame)
    reach = tee + cfg.reach_m / bin_width_m()
    far_bin = tee + 0.5 * cfg.reach_m / bin_width_m()
    best = (-np.inf, None, None, None)
    for first in range(n_frames):
        frames = np.arange(first, n_frames)
        for start in range(tee + cfg.start_min_bins, tee + cfg.start_max_bins + 1):
            for speed in speeds:
                if tol is not None and abs(first - (start - tee) / speed - impact_frame) > tol:
                    continue
                bins = start + speed * (frames - first)
                cols = np.rint(bins).astype(int) - bin0
                inside = (cols >= 0) & (cols < n_bins)
                if inside.sum() < cfg.min_points or bins[inside].max() < reach:
                    continue
                values = local[frames[inside], cols[inside]]
                far = bins[inside] >= far_bin
                finite = np.isfinite(values)
                if finite.sum() < cfg.min_points or (finite & far).sum() < 2:
                    continue
                score = float(min(np.median(values[finite]), np.median(values[finite & far])))
                if score > best[0]:
                    best = (score, first, start, float(speed))
    return best


def main(session_path, replay_path, folder, out_path):
    captures = {}
    for line in open(session_path, encoding="utf-8"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") == "iwr6843_capture":
            captures[str(entry.get("capture_path") or "").rsplit("/", 1)[-1]] = entry
    replay = {row["dump"]: row for row in json.loads(Path(replay_path).read_text(encoding="utf-8"))}
    cfg = OutwardLineCfg()
    rows = []
    for path in sorted(Path(folder).glob("*.l3dump")):
        row = replay[path.name]
        cap = captures.get(path.name) or {}
        meta, cube = parse_dump(path.read_bytes())
        maps = frame_maps(meta, cube)
        local = _local_excess(np.array(maps["mti_db"], dtype=float))
        bin0, tee = int(maps["bin0"]), int(row["tee_bin"])
        period_s = row["frame_period_us"] * 1e-6
        fire = row["board_fire"]["fire_frame"]
        offset_ms = (cap.get("fire_record") or {}).get("offset_ms") or 0.0
        impact_frame = fire + offset_ms / (period_s * 1000.0)
        free = search(local, bin0, tee, period_s, cfg)
        ops_mph = cap.get("ball_speed_mph")
        out = {
            "rec": int(path.stem.rsplit("_", 1)[-1]),
            "board_score_db": (cap.get("no_ball") or {}).get("verdict", {}).get("score_db"),
            "free_score_db": round(free[0], 2),
            "free_line": f"f{free[1]} b{free[2]} {free[3]:.2f}",
            "free_tee_crossing_minus_impact_frames": round(free[1] - (free[2] - tee) / free[3] - impact_frame, 2),
            "free_rate_mph": round(free[3] * bin_width_m() / period_s * MPH_PER_MPS, 1),
            "ops_ball_raw_mph": None if ops_mph is None else round(ops_mph, 1),
            "impact_frame": round(impact_frame, 2),
        }
        for tol in TOLERANCES:
            got = search(local, bin0, tee, period_s, cfg, impact_frame, tol)
            key = f"tol{tol:g}"
            out[f"{key}_score_db"] = None if got[1] is None else round(got[0], 2)
            out[f"{key}_line"] = None if got[1] is None else f"f{got[1]} b{got[2]} {got[3]:.2f}"
            out[f"{key}_rate_mph"] = None if got[1] is None else round(got[3] * bin_width_m() / period_s * MPH_PER_MPS, 1)
        trig = cap.get("trigger_timestamp")
        out["dump_duration_s"] = cap.get("dump_duration_s")
        out["capture_logged_at"] = str(cap.get("ts") or "")[11:23]
        out["trigger_at"] = path.stem.split("_")[2][:2] + ":" + path.stem.split("_")[2][2:4] + ":" + path.stem.split("_")[2][4:] + "." + path.stem.split("_")[3]
        out["trigger_epoch"] = trig
        rows.append(out)
    with open(out_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    keys = list(rows[0])
    print(" | ".join(keys))
    for row in rows:
        print(" | ".join(str(row[k]) for k in keys))


if __name__ == "__main__":
    main(*sys.argv[1:5])
