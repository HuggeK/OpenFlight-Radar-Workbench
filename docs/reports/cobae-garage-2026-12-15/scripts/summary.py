"""Counts used in the README, from the files the other scripts wrote.

Usage: summary.py <data folder> <out.json>
Standard library only.
"""

import csv
import json
import statistics
import sys
from collections import Counter
from pathlib import Path


def num(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def main(data_dir, out_path):
    data = Path(data_dir)
    with open(data / "per_capture.csv", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    replay = json.loads((data / "replay.json").read_text(encoding="utf-8"))
    lines = json.loads((data / "outward_lines.json").read_text(encoding="utf-8"))
    with open(data / "board_vs_replay.csv", encoding="utf-8", newline="") as handle:
        compare = list(csv.DictReader(handle))
    practice = [r for r in rows if r["kind"] == "practice"]
    shots = [r for r in rows if r["kind"] == "shot"]
    shots_no7 = [r for r in shots if r["rec"] != "7"]
    out = {}

    out["fire"] = {
        "by_rule": Counter(f"{r['fire_source']}/{r['fire_cause']}" for r in rows),
        "club_points_practice": [int(r["fire_club_points"]) for r in practice],
        "club_points_shots": [int(r["fire_club_points"]) for r in shots],
        "floor_min_max": [min(num(r["fire_floor"]) for r in rows), max(num(r["fire_floor"]) for r in rows)],
    }
    peak_over_floor = {}
    for r in replay:
        fire = r["board_fire"]
        stats = [v for _, v in fire.get("max_stat") or []]
        if stats and fire.get("floor"):
            peak_over_floor[int(r["dump"][-10:-7])] = round(max(stats) / fire["floor"], 1)
    out["fire"]["max_stat_over_floor_by_rec"] = peak_over_floor

    out["no_ball"] = {
        "practice_scores_db": [num(r["nb_score_db"]) for r in practice],
        "shot_scores_db_excluding_rec7": sorted(num(r["nb_score_db"]) for r in shots_no7),
        "rec7_score_db": num(next(r for r in rows if r["rec"] == "7")["nb_score_db"]),
        "ops_ball_fits_true": sum(r["ops_ball_fits"] == "True" for r in rows),
        "practice_swing_flag_true": sum(r["practice_swing"] == "True" for r in rows),
        "cost_ms_min_max": [min(num(r["nb_cost_ms"]) for r in rows), max(num(r["nb_cost_ms"]) for r in rows)],
        "practice_ops_smash_raw": [round(num(r["ops_ball_raw_mph"]) / num(r["ops_club_mph"]), 2) for r in practice],
        "shot_ops_smash_raw_excluding_rec7": sorted(
            round(num(r["ops_ball_raw_mph"]) / num(r["ops_club_mph"]), 2) for r in shots_no7),
        "practice_line_rate_mph": [num(r["nb_outward_mph"]) for r in practice],
        "practice_ops_ball_raw_mph": [num(r["ops_ball_raw_mph"]) for r in practice],
        "practice_line_first_frame_ms_after_fire": [
            (int(r["nb_first_frame"]) - 8) * 2 for r in practice],
    }

    out["line"] = {
        "why_practice": Counter(r["line_why"] for r in practice),
        "why_shots": Counter(r["line_why"] for r in shots),
        "coherent_zero_shots_excluding_rec7": [r["rec"] for r in shots_no7 if r["line_coherent"] == "0"],
        "line_minus_ops_mph": {
            r["rec"]: [r["line_why"], num(r["line_minus_ops_mph"])] for r in shots if num(r["line_minus_ops_mph"]) is not None},
        "replay_offset_mps": {c["rec"]: [c["replay_line_why"], num(c["replay_line_offset_mps"])] for c in compare
                              if c["replay_line_why"] not in ("few", "none")},
    }

    pi = [(r["rec"], num(r["pi_vla_deg"]), num(r["pi_two8_deg"]), num(r["pi_four4_deg"]), r["pi_status"]) for r in shots]
    got = [p for p in pi if p[1] is not None]
    out["pi_angle"] = {
        "shots_with_angle": len(got),
        "min_max_deg": [min(p[1] for p in got), max(p[1] for p in got)],
        "median_deg": statistics.median(p[1] for p in got),
        "component_gap_over_5deg": [p[0] for p in got if p[2] is not None and p[3] is not None and abs(p[2] - p[3]) > 5.0],
        "practice_status": Counter(r["pi_status"] for r in practice),
        "practice_angles_deg": [num(r["pi_vla_deg"]) for r in practice],
    }

    out["onboard"] = {
        "verdict_all": Counter(r["ob_verdict"] for r in rows),
        "verdict_shots_excluding_rec7": Counter(r["ob_verdict"] for r in shots_no7),
        "verdict_practice": Counter(r["ob_verdict"] for r in practice),
        "ball_speed_minus_ops_mph": {
            r["rec"]: round(num(r["ob_ball_mph"]) - num(r["ops_ball_raw_mph"]), 1)
            for r in shots_no7 if num(r["ob_ball_mph"]) is not None},
        "shots_without_ball_speed": [r["rec"] for r in shots_no7 if num(r["ob_ball_mph"]) is None],
        "vla": {r["rec"]: [num(r["ob_vla_deg"]), r["ob_vla_usable"], num(r["pi_vla_deg"])] for r in rows
                if num(r["ob_vla_deg"]) is not None},
        "hla": {r["rec"]: [num(r["ob_hla_deg"]), r["ob_hla_usable"], r["ob_hla_implausible"], num(r["pi_hla_deg"])]
                for r in rows if num(r["ob_hla_deg"]) is not None},
        "club_mph_board_vs_ops": {r["rec"]: [num(r["ob_club_mph"]), num(r["ops_club_mph"])] for r in rows},
    }

    out["replay"] = {
        "no_ball_same": sum(str(c["board_no_ball"]) == str(c["replay_no_ball"]) for c in compare),
        "score_within_0.02_db": sum(c["score_match"] == "True" for c in compare),
        "line_why_same": sum(c["board_line_why"] == c["replay_line_why"] for c in compare),
        "line_why_differs": [c["rec"] for c in compare if c["board_line_why"] != c["replay_line_why"]],
        "line_points_same": sum(c["board_line_points"] == c["replay_line_points"] for c in compare),
        "replay_fire_frames": Counter(c["replay_fire_frame"] for c in compare),
        "snr_same_frame_as_snr3": {
            snr: sum(c[f"fire_frame_snr{snr}"] == c["fire_frame_snr3"] and c["fire_frame_snr3"] != "" for c in compare)
            for snr in (1, 2, 6)},
        "snr_differs": {snr: {c["rec"]: [c[f"fire_frame_snr{snr}"], c["fire_frame_snr3"]] for c in compare
                              if c[f"fire_frame_snr{snr}"] != c["fire_frame_snr3"]} for snr in (1, 2, 6)},
        "board_ball_speed_vs_replay_mph": {c["rec"]: [num(c["board_ob_ball_mph"]), num(c["replay_ball_mph"])] for c in compare},
    }

    # The strong return 0.3-0.6 m past the tee bin, 12-22 ms after the fire.
    lingering = {}
    for entry in lines:
        tee, fire = entry["tee_bin"], entry["fire_frame"]
        hits = [f for f in entry["frames"]
                if 6 <= f["frame"] - fire <= 11 and f.get("peak_bin") is not None
                and 7 <= f["peak_bin"] - tee <= 12 and f["peak_excess_db"] >= 10.0]
        lingering[int(entry["dump"][-10:-7])] = len(hits)
    out["lingering_return"] = {
        "frames_of_6_with_peak_7_to_12_bins_past_tee_over_10db": lingering,
        "captures_with_3_or_more": sum(v >= 3 for v in lingering.values()),
    }

    def plain(value):
        if isinstance(value, Counter):
            return dict(value)
        if isinstance(value, dict):
            return {str(k): plain(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [plain(v) for v in value]
        return value

    text = json.dumps(plain(out), indent=1)
    Path(out_path).write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
