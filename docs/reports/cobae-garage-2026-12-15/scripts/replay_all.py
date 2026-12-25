"""Replay every dump through the compiled firmware modules and compare with the board.

Usage (from a synced checkout of feat/iwr-self-trigger, so `openflight` imports):
    uv run python -I replay_all.py <dump folder> <out.json>

Per dump:
  * the board's own fire (the dump's fire record) and the session log's verdict;
  * the replay as the board ran it (session/fire-record options, ball search on);
  * the compiled l3_outward.c verdict on the dump's frames;
  * the replay's trigger at SNR 1, 2, 3 and 6 (everything else unchanged).
Reads only; writes the JSON given as the second argument.
"""

import ctypes
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

from openflight.iwr6843 import firmware_host as fw
from openflight.iwr6843 import firmware_replay as fr
from openflight.iwr6843.dump import parse_dump
from openflight.iwr6843.dump_viewer import (
    ViewerOptions,
    board_fire,
    replay_config,
    session_context,
    tee_bin_for,
)
from openflight.iwr6843.outward_line import firmware_verdict

SNRS = (1.0, 2.0, 3.0, 6.0)


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, (np.floating, float)):
        value = float(value)
        return value if np.isfinite(value) else None
    if isinstance(value, np.integer):
        return int(value)
    return value


def summary(result):
    line = result.ball_line
    return {
        "fired_frame": result.fired_frame,
        "range_frame": result.range_frame,
        "leave_frame": result.leave_frame,
        "impact_status": result.impact_status,
        "leave_status": result.leave_status,
        "shot_status": result.shot_status,
        "ball_status": result.ball_status,
        "club_points": len(result.points),
        "ball_points": len(result.ball_points),
        "club_speed_mps": result.speed_mps,
        "launch": None if result.launch is None else asdict(result.launch),
        "live_launch": None if result.live_launch is None else asdict(result.live_launch),
        "ball_line": None if line is None else asdict(line),
        "impact_fit": None if result.impact_fit is None else asdict(result.impact_fit),
        "trigger_summary": result.trigger_summary,
    }


def one(path, lib):
    raw = path.read_bytes()
    meta, cube = parse_dump(raw)
    ctx = session_context(path) or {}
    options = ViewerOptions.from_mapping(ctx.get("defaults") or {})
    config = replace(replay_config(options), ball_search=True)
    fire = board_fire(meta) or {}
    out = {
        "dump": path.name,
        "n_frames": int(meta["n_frames"]),
        "frame_period_us": int(meta.get("frame_period_us") or 0),
        "freeze_frame": fr.freeze_frame(meta),
        "options": clean(asdict(options)),
        "tee_bin": tee_bin_for(options),
        "board_fire": {
            k: fire.get(k)
            for k in ("source", "cause", "fire_frame", "impact_ms", "floor", "threshold", "snr", "band",
                      "region", "points", "points_held", "track_why", "leave_fired", "max_stat")
        },
        "windows": [list(fr.frame_window(meta, f)) for f in range(int(meta["n_frames"]))],
    }
    try:
        out["replay"] = summary(fr.replay_dump(raw, config, lib=lib))
    except Exception as exc:  # noqa: BLE001 - report, do not stop the batch
        out["replay_error"] = repr(exc)
    try:
        no, line = firmware_verdict(lib, meta, cube, config.tee_bin)
        out["outward"] = {
            "no_ball": bool(no),
            "found": bool(line.found),
            "score_db": float(line.scoreDb),
            "first_frame": int(line.firstFrame),
            "start_bin": int(line.startBin),
            "bins_per_frame": float(line.binsPerFrame),
            "points": int(line.points),
        }
    except Exception as exc:  # noqa: BLE001
        out["outward_error"] = repr(exc)
    sweep = {}
    for snr in SNRS:
        try:
            result = fr.replay_dump(raw, replace(config, snr=snr, ball_search=False), lib=lib)
            sweep[str(snr)] = {
                "fired_frame": result.fired_frame,
                "range_frame": result.range_frame,
                "leave_frame": result.leave_frame,
                "impact_status": result.impact_status,
                "club_points": len(result.points),
                "ball_points": len(result.ball_points),
                "launch_speed_mps": None if result.launch is None else result.launch.speed_mps,
                "launch_vla_deg": None if result.launch is None else result.launch.vla_deg,
            }
        except Exception as exc:  # noqa: BLE001
            sweep[str(snr)] = {"error": repr(exc)}
    out["snr_sweep"] = sweep
    return clean(out)


def main(folder, out_path):
    lib = fr._default_library()  # pylint: disable=protected-access
    rows = [one(path, lib) for path in sorted(Path(folder).glob("*.l3dump"))]
    Path(out_path).write_bytes(json.dumps(rows, indent=1).encode("utf-8"))
    for row in rows:
        rep = row.get("replay") or {}
        line = rep.get("ball_line") or {}
        outward = row.get("outward") or {}
        board = row["board_fire"]
        sweep = " ".join(
            f"snr{snr}:{(row['snr_sweep'][snr]).get('fired_frame')}" for snr in row["snr_sweep"]
        )
        print(
            f"{row['dump'][-10:-7]} board {board['source']}/{board['cause']} f{board['fire_frame']}"
            f" | replay f{rep.get('fired_frame')} (range {rep.get('range_frame')} leave {rep.get('leave_frame')})"
            f" | outward no_ball={outward.get('no_ball')} {outward.get('score_db', float('nan')):.2f} dB"
            f" f{outward.get('first_frame')} b{outward.get('start_bin')} {outward.get('bins_per_frame', 0):.2f}"
            f" | line {line.get('why')} {line.get('points')}/{line.get('coherent')} {line.get('speed_mps', 0):.1f}"
            f" adopted={line.get('adopted')} | {sweep} | {row.get('replay_error', '')}"
        )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
