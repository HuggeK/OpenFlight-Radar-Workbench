"""Board (session log) against the firmware replay, one row per capture.

Usage: compare_replay.py <per_capture.csv> <replay.json> <out.csv>
Standard library only.
"""

import csv
import json
import sys

MPH_PER_MPS = 2.2369362920544


def num(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def main(csv_path, replay_path, out_path):
    with open(csv_path, encoding="utf-8", newline="") as handle:
        board = list(csv.DictReader(handle))
    with open(replay_path, encoding="utf-8") as handle:
        replay = {row["dump"]: row for row in json.load(handle)}
    rows = []
    for b in board:
        r = replay[b["dump"]]
        rep = r.get("replay") or {}
        line = rep.get("ball_line") or {}
        launch = rep.get("launch") or {}
        live = rep.get("live_launch") or {}
        outward = r.get("outward") or {}
        sweep = r["snr_sweep"]
        board_score = num(b["nb_score_db"])
        rows.append({
            "rec": b["rec"],
            "label": b["label"],
            "board_fire": f"{b['fire_source']}/{b['fire_cause']}",
            "board_fire_frame": r["board_fire"]["fire_frame"],
            "replay_fire_frame": rep.get("fired_frame"),
            "replay_fire_rule": "leave" if rep.get("leave_frame") is not None and rep.get("range_frame") is None
            else ("range" if rep.get("range_frame") is not None else "none"),
            "replay_impact_status": rep.get("impact_status"),
            "board_no_ball": b["nb_no_ball"],
            "replay_no_ball": outward.get("no_ball"),
            "board_score_db": board_score,
            "replay_score_db": round(outward.get("score_db"), 2) if outward else None,
            "score_match": outward and board_score is not None and abs(outward["score_db"] - board_score) < 0.02,
            "board_line": f"f{b['nb_first_frame']} b{b['nb_start_bin']} {b['nb_bins_per_frame']}",
            "replay_line": f"f{outward.get('first_frame')} b{outward.get('start_bin')} {outward.get('bins_per_frame', 0):.2f}",
            "board_line_why": b["line_why"],
            "replay_line_why": line.get("why"),
            "board_line_points": f"{b['line_points']}/{b['line_coherent']}",
            "replay_line_points": f"{line.get('points')}/{line.get('coherent')}",
            "replay_line_offset_mps": round(line["offset_mps"], 2) if line.get("offset_mps") is not None else None,
            "board_launch_replaced": b["launch_replaced"],
            "replay_adopted": line.get("adopted"),
            "board_ob_ball_mph": b["ob_ball_mph"],
            "replay_ball_mph": round(launch["speed_mps"] * MPH_PER_MPS, 1) if launch.get("speed_mps") else None,
            "replay_live_ball_mph": round(live["speed_mps"] * MPH_PER_MPS, 1) if live.get("speed_mps") else None,
            "board_ob_vla_deg": b["ob_vla_deg"],
            "replay_vla_deg": round(launch["vla_deg"], 1) if launch.get("vla_deg") is not None else None,
            "replay_angle_why": launch.get("angle_why"),
            "replay_ball_points": rep.get("ball_points"),
            "board_ob_ball_points": b["ob_ball_points"],
            "ops_ball_raw_mph": b["ops_ball_raw_mph"],
            "pi_vla_deg": b["pi_vla_deg"],
            "fire_frame_snr1": sweep["1.0"].get("fired_frame"),
            "fire_frame_snr2": sweep["2.0"].get("fired_frame"),
            "fire_frame_snr3": sweep["3.0"].get("fired_frame"),
            "fire_frame_snr6": sweep["6.0"].get("fired_frame"),
        })
    with open(out_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    keys = ["rec", "label", "board_fire", "replay_fire_frame", "replay_fire_rule", "score_match", "board_line_why",
            "replay_line_why", "board_line_points", "replay_line_points", "replay_line_offset_mps", "board_ob_ball_mph",
            "replay_ball_mph", "replay_live_ball_mph", "board_ob_vla_deg", "replay_vla_deg", "replay_angle_why",
            "board_ob_ball_points", "replay_ball_points", "ops_ball_raw_mph", "pi_vla_deg"]
    print(" | ".join(keys))
    for row in rows:
        print(" | ".join(str(row[k]) for k in keys))
    print("\nimpact status per rec:")
    for row in rows:
        print(row["rec"], row["replay_impact_status"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
