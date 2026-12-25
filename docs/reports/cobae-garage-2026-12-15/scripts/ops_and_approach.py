"""What the OPS243 raw I/Q and the IWR pre-impact frames hold for each capture.

Usage (from a synced checkout of feat/iwr-self-trigger):
    uv run python -I ops_and_approach.py <session.jsonl> <replay.json> <dump folder> <out.json>

OPS: each rolling_buffer_capture's 4096 I/Q samples (30 ksps, 24.125 GHz, wavelength 0.01243 m,
positive frequency = outbound, as rolling_buffer/processor.py reads them). Short-time FFT
(256 samples = 8.5 ms, step 64); per capture the ADC range, how many windows hold an outbound
peak over 40 mph at 10x the capture's median spectral level, and the strongest such peak.
IWR: the board's fire-record club points and, per frame, the strongest burst-MTI cell in the
trigger's region (tee - 12 .. tee + 3 bins) in dB over that bin's median across frames.
"""

import json
import sys
from pathlib import Path

import numpy as np

from openflight.iwr6843.dump import parse_dump
from openflight.iwr6843.dump_viewer import frame_maps

SAMPLE_RATE = 30000.0
WAVELENGTH_M = 0.01243
MPH_PER_MPS = 2.2369362920544
N_FFT = 256
STEP = 64
FAST_MPH = 40.0


def ops_stats(entry):
    i = np.array(entry["i_samples"], dtype=float)
    q = np.array(entry["q_samples"], dtype=float)
    signal = (i - i.mean()) + 1j * (q - q.mean())
    window = np.hanning(N_FFT)
    speeds = np.fft.fftfreq(N_FFT, 1.0 / SAMPLE_RATE) * WAVELENGTH_M / 2.0 * MPH_PER_MPS
    rows = []
    for start in range(0, len(signal) - N_FFT + 1, STEP):
        rows.append(np.abs(np.fft.fft(signal[start:start + N_FFT] * window)))
    spec = np.array(rows)
    level = float(np.median(spec))
    out_mask = speeds >= FAST_MPH
    in_mask = speeds <= -FAST_MPH
    slow_mask = (speeds > 3.0) & (speeds < FAST_MPH)
    fast = spec[:, out_mask]
    peak_window = int(np.argmax(fast.max(axis=1)))
    peak_bin = int(np.argmax(fast[peak_window]))
    strong = fast.max(axis=1) > 10.0 * level
    slow = spec[:, slow_mask]
    slow_window = int(np.argmax(slow.max(axis=1)))
    return {
        "shot_number": entry.get("shot_number"),
        "i_min": float(i.min()), "i_max": float(i.max()), "q_min": float(q.min()), "q_max": float(q.max()),
        "at_rail_samples": int(((i <= 8) | (i >= 4087) | (q <= 8) | (q >= 4087)).sum()),
        "rms": float(np.sqrt(np.mean(np.abs(signal) ** 2))),
        "median_level": level,
        "windows": int(spec.shape[0]),
        "windows_fast_outbound": int(strong.sum()),
        "fast_outbound_peak_mph": float(speeds[out_mask][peak_bin]),
        "fast_outbound_peak_over_median": float(fast.max() / level),
        "fast_outbound_peak_ms": float((peak_window * STEP + N_FFT / 2) / SAMPLE_RATE * 1000.0),
        "fast_inbound_peak_over_median": float(spec[:, in_mask].max() / level),
        "slow_outbound_peak_mph": float(speeds[slow_mask][int(np.argmax(slow[slow_window]))]),
        "slow_outbound_peak_over_median": float(slow.max() / level),
        "trigger_offset_ms": entry.get("trigger_offset_ms"),
        "ops_ball_mph": entry.get("ball_speed_mph"),
        "ops_club_mph": entry.get("club_speed_mph"),
        "impact_source": entry.get("impact_source"),
        "impact_reason": entry.get("impact_reason"),
    }


def approach(path, row):
    meta, cube = parse_dump(path.read_bytes())
    maps = frame_maps(meta, cube)
    bin0 = int(maps["bin0"])
    mti = np.array(maps["mti_db"], dtype=float)
    vel = np.array(maps["velocity_mps"], dtype=float)
    with np.errstate(all="ignore"):
        excess = mti - np.nanmedian(mti, axis=0)[None, :]
    tee = int(row["tee_bin"])
    lo, hi = tee - 12 - bin0, tee + 3 - bin0 + 1
    frames = []
    for frame in range(mti.shape[0]):
        region = excess[frame, max(lo, 0):hi]
        if not np.isfinite(region).any():
            frames.append({"frame": frame, "peak_bin": None})
            continue
        top = int(np.nanargmax(region)) + max(lo, 0)
        frames.append({"frame": frame, "peak_bin": top + bin0, "excess_db": float(excess[frame, top]),
                       "velocity_mps": float(vel[frame, top])})
    whole = excess[np.isfinite(excess)]
    return {
        "dump": path.name,
        "fire_frame": row["board_fire"]["fire_frame"],
        "fire_points": row["board_fire"]["points"],
        "fire_points_held": row["board_fire"]["points_held"],
        "region_frames": frames,
        "max_excess_db_anywhere": float(whole.max()),
        "cells_over_10db": int((whole > 10.0).sum()),
    }


def main(session_path, replay_path, folder, out_path):
    ops = []
    for line in open(session_path, encoding="utf-8"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") == "rolling_buffer_capture":
            ops.append(ops_stats(entry))
    replay = {row["dump"]: row for row in json.loads(Path(replay_path).read_text(encoding="utf-8"))}
    iwr = [approach(path, replay[path.name]) for path in sorted(Path(folder).glob("*.l3dump"))]
    Path(out_path).write_bytes(json.dumps({"ops": ops, "iwr": iwr}, indent=1).encode("utf-8"))
    print("OPS: rec | I range | Q range | rail samples | rms | fast-outbound windows/total | peak mph, x median, ms |"
          " fast inbound x median | slow outbound mph, x median | OPS ball/club | impact source")
    for index, s in enumerate(ops, 1):
        print(f"{index:2d} | {s['i_min']:.0f}-{s['i_max']:.0f} | {s['q_min']:.0f}-{s['q_max']:.0f} | {s['at_rail_samples']:4d} |"
              f" {s['rms']:7.1f} | {s['windows_fast_outbound']:2d}/{s['windows']} | {s['fast_outbound_peak_mph']:6.1f},"
              f" {s['fast_outbound_peak_over_median']:7.1f}, {s['fast_outbound_peak_ms']:5.1f} |"
              f" {s['fast_inbound_peak_over_median']:6.1f} | {s['slow_outbound_peak_mph']:5.1f},"
              f" {s['slow_outbound_peak_over_median']:7.1f} | {s['ops_ball_mph']}/{s['ops_club_mph']} |"
              f" {s['impact_source']} {s['impact_reason'] or ''}")
    print("\nIWR: rec | cells >10 dB | max excess | fire points (dump frame:bin:velocity m/s) |"
          " region peak per frame 0..fire+2 (bin:dB)")
    for index, r in enumerate(iwr, 1):
        points = " ".join(f"{p['dump_frame']}:{p['range_bin']:.1f}:{p['radial_velocity_mps']:+.1f}" for p in r["fire_points"])
        frames = " ".join(
            "-" if f["peak_bin"] is None else f"{f['peak_bin']}:{f['excess_db']:.0f}"
            for f in r["region_frames"][: (r["fire_frame"] or 8) + 3]
        )
        print(f"{index:2d} | {r['cells_over_10db']:4d} | {r['max_excess_db_anywhere']:5.1f} |"
              f" held {r['fire_points_held']}: {points} | {frames}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
