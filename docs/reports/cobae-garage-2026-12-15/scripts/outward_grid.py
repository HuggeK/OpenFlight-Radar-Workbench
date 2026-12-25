"""Show what the outward (no-ball) line of a dump sits on.

Usage (from a synced checkout of feat/iwr-self-trigger):
    uv run python -I outward_grid.py <replay.json> <out.json> <dump> [<dump> ...]

For each dump: the burst-MTI residual energy per frame and bin as excess over the bin's own
median across frames (dB, what l3_outward scores), printed from the tee bin outward, with the
board's line cells marked; the lag-1 Doppler velocity (aliased, +-9 m/s span) at each line cell;
and per frame the strongest cell beyond the tee. Line cells come from replay.json (the compiled
l3_outward.c result, which matched the board's logged line on all 17 dumps).
"""

import json
import sys
from pathlib import Path

import numpy as np

from openflight.iwr6843.dump import parse_dump
from openflight.iwr6843.dump_viewer import frame_maps

BIN_M = 6.0 / 128.0


def main(replay_path, out_path, dumps):
    replay = {row["dump"]: row for row in json.loads(Path(replay_path).read_text(encoding="utf-8"))}
    out = []
    for name in dumps:
        path = Path(name)
        row = replay[path.name]
        meta, cube = parse_dump(path.read_bytes())
        maps = frame_maps(meta, cube)
        bin0 = int(maps["bin0"])
        mti = np.array(maps["mti_db"], dtype=float)
        vel = np.array(maps["velocity_mps"], dtype=float)
        with np.errstate(all="ignore"):
            excess = mti - np.nanmedian(mti, axis=0)[None, :]
        tee = int(row["tee_bin"])
        line = row["outward"]
        fire = row["board_fire"]["fire_frame"]
        period_ms = row["frame_period_us"] / 1000.0
        cells = {}
        if line["found"]:
            for frame in range(line["first_frame"], mti.shape[0]):
                cell = int(round(line["start_bin"] + line["bins_per_frame"] * (frame - line["first_frame"])))
                if 0 <= cell - bin0 < mti.shape[1]:
                    cells[frame] = cell
        print(f"\n=== {path.name}  tee bin {tee}  board fire frame {fire}  line: {line}")
        print(f"grid bins {bin0}..{bin0 + mti.shape[1] - 1}; columns = bin {tee}..{min(tee + 34, bin0 + mti.shape[1] - 1)}"
              "; value = excess dB (clipped 0..99), [..] = line cell")
        header = "fr  ms  " + "".join(f"{b:4d}" for b in range(tee, min(tee + 35, bin0 + mti.shape[1])))
        print(header)
        frames_out = []
        for frame in range(mti.shape[0]):
            text = f"{frame:2d} {((frame - fire) * period_ms):+4.0f} "
            for b in range(tee, min(tee + 35, bin0 + mti.shape[1])):
                value = excess[frame, b - bin0]
                cell = "  . " if not np.isfinite(value) else f"{int(np.clip(round(value), -9, 99)):3d} "
                if cells.get(frame) == b:
                    cell = f"[{cell.strip():>2}]"
                text += cell
            beyond = excess[frame, tee + 1 - bin0:]
            entry = {"frame": frame, "ms_from_fire": (frame - fire) * period_ms}
            if np.isfinite(beyond).any():
                top = int(np.nanargmax(beyond)) + tee + 1
                entry.update(peak_bin=top, peak_excess_db=float(np.nanmax(beyond)),
                             peak_velocity_mps=float(vel[frame, top - bin0]))
            if frame in cells:
                b = cells[frame]
                near = excess[frame, max(b - 1 - bin0, 0):b + 2 - bin0]
                entry.update(line_bin=b, line_excess_db=float(np.nanmax(near)) if np.isfinite(near).any() else None,
                             line_velocity_mps=float(vel[frame, b - bin0]) if np.isfinite(vel[frame, b - bin0]) else None)
            frames_out.append(entry)
            print(text)
        print("frame  ms   line bin (m past tee)  excess dB  lag-1 velocity m/s | strongest cell past tee: bin, dB, velocity")
        for entry in frames_out:
            if "line_bin" not in entry and entry["ms_from_fire"] < 0:
                continue
            line_part = "      -"
            if "line_bin" in entry:
                lv = entry["line_velocity_mps"]
                le = entry["line_excess_db"]
                line_part = (f"{entry['line_bin']:3d} ({(entry['line_bin'] - tee) * BIN_M:+.2f})  "
                             f"{le if le is None else round(le, 1)}  {lv if lv is None else round(lv, 1)}")
            peak_part = ""
            if "peak_bin" in entry:
                peak_part = f"{entry['peak_bin']:3d}, {entry['peak_excess_db']:.1f}, {entry['peak_velocity_mps']:+.1f}"
            print(f"{entry['frame']:3d} {entry['ms_from_fire']:+5.0f}   {line_part} | {peak_part}")
        out.append({"dump": path.name, "tee_bin": tee, "fire_frame": fire, "line": line, "frames": frames_out})
    Path(out_path).write_bytes(json.dumps(out, indent=1).encode("utf-8"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
