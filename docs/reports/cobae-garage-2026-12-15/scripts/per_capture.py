"""Join Cobae's notes (P/S labels) with the session log, one row per capture.

Usage: per_capture.py <session.jsonl> <out.csv>

Reads only the session JSONL. The label map is typed in from notes.txt
(Rec = recording number = shot_number = the dump's trailing _NNN).
"""

import csv
import json
import sys

MPH_PER_MPS = 2.2369362920544
BIN_M = 6.0 / 128.0
FRAME_S = 0.002

# From notes.txt. Swings that did not trigger (W1-W3, P2, S12, S14, S15) have no row.
LABELS = {
    1: ("P1", "practice", "practice swing at tee"),
    2: ("P3", "practice", "practice swing at tee"),
    3: ("P4", "practice", "practice swing at tee"),
    4: ("P5", "practice", "practice swing at tee"),
    5: ("S1", "shot", "9i good compression, pulled right"),
    6: ("S2", "shot", "9i heel mishit"),
    7: ("S3", "shot", "9i good contact, leaked left, ~155 yd; OPS read 24.8 mph"),
    8: ("S4", "shot", "9i good contact, straight, ~150-155 yd"),
    9: ("S5", "shot", "9i good contact, straight, slight fade"),
    10: ("S6", "shot", "9i good contact, straight"),
    11: ("S7", "shot", "9i straight, slightly left"),
    12: ("S8", "shot", "9i good contact, straight, a little left"),
    13: ("S9", "shot", "9i good contact"),
    14: ("S10", "shot", "9i faded left"),
    15: ("S11", "shot", "9i good contact, draw"),
    16: ("S13", "shot", "9i thin"),
    17: ("S16", "shot", "9i (label by timing: S16, not S14)"),
}


def get(d, *keys):
    for key in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(key)
    return d


def r(value, nd=2):
    return round(value, nd) if isinstance(value, (int, float)) and not isinstance(value, bool) else value


def metric(onboard, name):
    m = get(onboard, "metrics", name) or {}
    return m.get("value"), m.get("usable"), m.get("implausible"), m.get("radial_only")


def main(session_path, out_path):
    shots, captures, triggers = {}, {}, []
    for line in open(session_path, encoding="utf-8"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        kind = entry.get("type") or entry.get("event")
        if kind == "shot_detected":
            shots[entry.get("shot_number")] = entry
        elif kind == "iwr6843_capture":
            captures[entry.get("shot_number")] = entry
        elif kind == "trigger_event":
            triggers.append(entry)
    rows = []
    for index, number in enumerate(sorted(captures)):
        cap, shot = captures[number], shots.get(number) or {}
        trig = triggers[index] if index < len(triggers) else {}
        fire = cap.get("fire_record") or {}
        aim = cap.get("trigger_aim") or {}
        verdict = get(cap, "no_ball", "verdict") or {}
        meas = cap.get("measurement") or {}
        comps = meas.get("components_deg") or {}
        onboard = shot.get("iwr6843_onboard") or {}
        label, kind, note = LABELS.get(number, ("?", "?", ""))
        ob_ball, ob_ball_ok, ob_ball_impl, ob_ball_radial = metric(onboard, "ball_speed")
        ob_vla, ob_vla_ok, ob_vla_impl, _ = metric(onboard, "vertical_launch")
        ob_hla, ob_hla_ok, ob_hla_impl, _ = metric(onboard, "horizontal_launch")
        ob_club, ob_club_ok, ob_club_impl, ob_club_radial = metric(onboard, "club_speed")
        ob_range, _, _, _ = metric(onboard, "impact_range")
        line_mps = verdict.get("line_speed_mps") or None
        bpf = verdict.get("bins_per_frame")
        ops_raw = trig.get("ball_speed_mph")
        rows.append(
            {
                "rec": number,
                "label": label,
                "kind": kind,
                "note": note,
                "dump": str(cap.get("capture_path") or "").rsplit("/", 1)[-1],
                "time": str(shot.get("timestamp") or "")[11:19],
                "fire_source": fire.get("source"),
                "fire_cause": fire.get("cause"),
                "fire_track_why": fire.get("track_why"),
                "fire_leave_fired": fire.get("leave_fired"),
                "fire_dest_bin": fire.get("dest_bin"),
                "fire_tee_bin": fire.get("tee_bin"),
                "fire_floor": r(fire.get("floor"), 0),
                "fire_threshold": r(fire.get("threshold"), 0),
                "fire_snr": fire.get("snr"),
                "fire_club_points": len(fire.get("points") or []),
                "fire_approach_bins": fire.get("approach_bins"),
                "fire_past_bins": fire.get("past_bins"),
                "fire_offset_ms": fire.get("offset_ms"),
                "fire_notice_us": fire.get("notice_us"),
                "fire_leave_start_bin": r(fire.get("leave_start_bin")),
                "aim": aim.get("aim"),
                "aim_dest_source": aim.get("dest_source"),
                "aim_tape_bin": aim.get("tape_bin"),
                "nb_no_ball": verdict.get("no_ball"),
                "nb_score_db": verdict.get("score_db"),
                "nb_first_frame": verdict.get("first_frame"),
                "nb_start_bin": verdict.get("start_bin"),
                "nb_bins_per_frame": bpf,
                "nb_outward_mph": r(bpf * BIN_M / FRAME_S * MPH_PER_MPS, 1) if bpf else None,
                "nb_points": verdict.get("points"),
                "nb_cost_ms": r((verdict.get("cost_us") or 0) / 1000.0, 1),
                "line_why": verdict.get("line_why"),
                "line_points": verdict.get("line_points"),
                "line_coherent": verdict.get("line_coherent"),
                "line_speed_mph": r(line_mps * MPH_PER_MPS, 1) if line_mps else None,
                "launch_replaced": verdict.get("launch_replaced"),
                "ops_ball_fits": get(cap, "no_ball", "ops_ball_fits"),
                "practice_swing": get(cap, "no_ball", "practice_swing"),
                "ops_ball_raw_mph": r(ops_raw, 1),
                "ops_ball_shown_mph": r(shot.get("ball_speed_mph"), 1),
                "ops_club_mph": r(shot.get("club_speed_mph"), 1),
                "ops_smash": r(shot.get("smash_factor")),
                "ops_peak_outbound_mph": r(trig.get("peak_outbound_mph"), 1),
                "ops_outbound_readings": trig.get("outbound_readings"),
                "ops_inbound_readings": trig.get("inbound_readings"),
                "line_minus_ops_mph": r(line_mps * MPH_PER_MPS - ops_raw, 1) if line_mps and ops_raw else None,
                "pi_status": meas.get("status"),
                "pi_vla_deg": r(meas.get("launch_angle_deg"), 1),
                "pi_two8_deg": r(comps.get("channel_two8_deg"), 1),
                "pi_four4_deg": r(comps.get("channel_four4_path_tdm_deg"), 1),
                "pi_component_std_deg": r(meas.get("component_std_deg"), 1),
                "pi_single_channel": meas.get("single_channel"),
                "pi_n_frames": meas.get("n_frames"),
                "pi_tracker_quality": meas.get("tracker_quality"),
                "pi_track_speed_mph": r(meas.get("track_speed_mph"), 1),
                "pi_hla_deg": r(meas.get("horizontal_deg"), 1),
                "pi_hla_status": meas.get("horizontal_status"),
                "shown_vla_deg": shot.get("launch_angle_vertical"),
                "shown_vla_source": shot.get("launch_angle_vertical_source"),
                "ob_verdict": onboard.get("verdict"),
                "ob_club_points": onboard.get("club_points"),
                "ob_ball_points": onboard.get("ball_points"),
                "ob_smash": r(onboard.get("smash")),
                "ob_impact_fit": get(onboard, "impact_fit", "verdict"),
                "ob_ball_out_why": get(onboard, "impact_fit", "tracks", "ball_out", "why"),
                "ob_ball_mph": r(ob_ball * MPH_PER_MPS, 1) if ob_ball else None,
                "ob_ball_usable": ob_ball_ok,
                "ob_ball_implausible": ob_ball_impl,
                "ob_ball_radial_only": ob_ball_radial,
                "ob_vla_deg": r(ob_vla, 1),
                "ob_vla_usable": ob_vla_ok,
                "ob_vla_implausible": ob_vla_impl,
                "ob_hla_deg": r(ob_hla, 1),
                "ob_hla_usable": ob_hla_ok,
                "ob_hla_implausible": ob_hla_impl,
                "ob_club_mph": r(ob_club * MPH_PER_MPS, 1) if ob_club else None,
                "ob_club_usable": ob_club_ok,
                "ob_club_implausible": ob_club_impl,
                "ob_club_radial_only": ob_club_radial,
                "ob_impact_range_m": r(ob_range, 3),
                "tilt_deg": r(get(shot, "inclinometer", "effective_iwr_tilt_deg")),
            }
        )
    with open(out_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {out_path}")
    cols = ["rec", "label", "fire_source", "fire_cause", "fire_club_points", "nb_no_ball", "nb_score_db",
            "nb_outward_mph", "line_why", "line_points", "line_coherent", "line_speed_mph", "launch_replaced",
            "ops_ball_raw_mph", "ops_club_mph", "ops_outbound_readings", "pi_status", "pi_vla_deg", "pi_two8_deg",
            "pi_four4_deg", "pi_hla_deg", "ob_verdict", "ob_ball_mph", "ob_vla_deg", "ob_vla_usable",
            "ob_hla_deg", "ob_club_mph", "ob_smash", "tilt_deg"]
    print(" | ".join(cols))
    for row in rows:
        print(" | ".join(str(row[c]) for c in cols))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
