#!/usr/bin/env python3
"""Pair OpenFlight triggers with the TrackMan export of the 2026-12-25 studio session.

Usage (from the zip's root):

    python analysis/pair_trackman.py 2026-12-25 2026-12-25/trackman/swingsync-2026-12-25.csv analysis

Reads every ``session_*.jsonl`` in the session folder, estimates the clock offset
between the Pi and TrackMan from the shot times, pairs them one to one, and writes
``shots_vs_trackman_2026-12-25.csv`` (one row per OpenFlight trigger or TrackMan
shot) and ``summary_2026-12-25.txt``. Standard library only.
"""

from __future__ import annotations

import csv
import glob
import json
import math
import os
import statistics
import sys
from datetime import datetime, timedelta, timezone

MPH_PER_KPH = 1 / 1.609344
MPH_PER_MPS = 2.2369363
YARDS_PER_M = 1.0936133
PI_UTC_OFFSET_H = 1  # the Pi logs local time (CET)
PAIR_TOLERANCE_S = 5.0


def num(text):
    try:
        return float(str(text).split()[0].replace("°", ""))
    except (ValueError, IndexError):
        return None


def signed(text, negative=("L", "closed", "out-to-in", "below", "before")):
    """'2.770 L' -> -2.77, '0.9° out-to-in' -> -0.9. Left / closed / out-to-in are negative."""
    value = num(text)
    if value is None:
        return None
    parts = str(text).split()
    if len(parts) > 1 and parts[1] in negative:
        return -abs(value)
    return value


def load_trackman(path):
    shots = []
    with open(path, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        if not row.get("Date"):
            continue  # the units row
        when = datetime.fromisoformat(row["Date"].replace("Z", "+00:00"))
        ball_kph, club_kph = num(row["Ball speed"]), num(row["Club speed"])
        shots.append(
            {
                "tm_shot": int(row["Shot number"]),
                "tm_time_utc": when,
                "tm_club": row["Club type"],
                "tm_ball_mph": ball_kph * MPH_PER_KPH if ball_kph else None,
                "tm_club_mph": club_kph * MPH_PER_KPH if club_kph else None,
                "tm_club_speed_source": row.get("Club speed source"),
                "tm_smash": num(row["Smash factor"]),
                "tm_vla_deg": num(row["Vertical Launch angle"]),
                "tm_hla_deg": signed(row["Horizontal Launch Angle"]),
                "tm_backspin_rpm": num(row["Backspin"]),
                "tm_carry_yd": (num(row["Carry"]) or 0) * YARDS_PER_M or None,
                "tm_attack_deg": num(row["Angle of attack"]),
                "tm_club_path_deg": signed(row["Club path"]),
            }
        )
    return shots


def get(d, *keys):
    for key in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(key)
    return d


def metric(onboard, name, scale=1.0):
    m = get(onboard, "metrics", name) or {}
    value = m.get("value")
    return (value * scale if value is not None else None), bool(m.get("usable"))


def ops_impact_after_trigger(ops_capture):
    """Where the OPS saw the club give way to the ball, against the trigger, in its own buffer."""
    if not ops_capture or ops_capture.get("impact_source") != "ops_transition":
        return None
    return ops_capture.get("impact_offset_from_trigger_ms")


def load_openflight(folder):
    triggers = []
    for path in sorted(glob.glob(os.path.join(folder, "session_*.jsonl"))):
        session = os.path.basename(path)
        start, captures, ops_captures, pending_rejects = {}, {}, {}, []
        shots = []
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                kind = entry.get("type")
                if kind == "session_start":
                    start = entry
                elif kind == "iwr6843_capture":
                    captures[entry.get("shot_number")] = entry
                elif kind == "shot_detected":
                    shots.append(entry)
                elif kind == "rolling_buffer_capture":
                    ops_captures[entry.get("shot_number")] = entry
                elif kind == "trigger_event" and not entry.get("accepted"):
                    pending_rejects.append(entry)
        iwr = get(start, "config", "iwr6843") or {}
        common = {
            "session": session,
            "tee_m": iwr.get("tee_slant_range_m"),
            "self_trigger": iwr.get("self_trigger"),
            "ball_detector": iwr.get("ball_detector"),
        }
        for shot in shots:
            cap = captures.get(shot.get("shot_number")) or {}
            onboard = shot.get("iwr6843_onboard") or {}
            meas = cap.get("measurement") or {}
            verdict = get(cap, "no_ball", "verdict") or {}
            fire = cap.get("fire_record") or {}
            board_ball, board_ball_ok = metric(onboard, "ball_speed", MPH_PER_MPS)
            board_club, board_club_ok = metric(onboard, "club_speed", MPH_PER_MPS)
            board_vla, board_vla_ok = metric(onboard, "vertical_launch")
            board_hla, board_hla_ok = metric(onboard, "horizontal_launch")
            line_speed = verdict.get("line_speed_mps")
            triggers.append(
                {
                    **common,
                    "of_kind": "shot",
                    "of_shot": shot.get("shot_number"),
                    "of_time_local": datetime.fromisoformat(shot["timestamp"]),
                    "of_club": shot.get("club"),
                    "dump": os.path.basename(cap.get("capture_path") or ""),
                    "ops_ball_mph": shot.get("ball_speed_mph"),
                    "ops_ball_raw_mph": shot.get("ball_speed_raw_mph"),
                    "ops_club_mph": shot.get("club_speed_mph"),
                    "ops_spin_rpm": shot.get("spin_rpm"),
                    "of_carry_yd": shot.get("estimated_carry_yards"),
                    "shown_vla_deg": shot.get("launch_angle_vertical"),
                    "shown_vla_source": shot.get("launch_angle_vertical_source"),
                    "pi_status": meas.get("status"),
                    "pi_vla_deg": meas.get("launch_angle_deg"),
                    "pi_hla_deg": meas.get("horizontal_deg"),
                    "pi_track_speed_mph": meas.get("track_speed_mph"),
                    "board_verdict": onboard.get("verdict"),
                    "board_club_points": onboard.get("club_points"),
                    "board_ball_points": onboard.get("ball_points"),
                    "board_ball_mph": board_ball,
                    "board_ball_usable": board_ball_ok,
                    "board_club_mph": board_club,
                    "board_club_usable": board_club_ok,
                    "board_vla_deg": board_vla,
                    "board_vla_usable": board_vla_ok,
                    "board_hla_deg": board_hla,
                    "board_hla_usable": board_hla_ok,
                    "board_smash": onboard.get("smash"),
                    "fire_source": fire.get("source"),
                    "fire_cause": fire.get("cause"),
                    "fire_club_points": len(fire.get("points") or []),
                    "no_ball": verdict.get("no_ball"),
                    "no_ball_score_db": verdict.get("score_db"),
                    "line_why": verdict.get("line_why"),
                    "line_points": verdict.get("line_points"),
                    "line_speed_mph": line_speed * MPH_PER_MPS if line_speed else None,
                    "launch_replaced": verdict.get("launch_replaced"),
                    "tilt_deg": get(shot, "inclinometer", "effective_iwr_tilt_deg"),
                    "trigger_epoch": cap.get("trigger_timestamp"),
                    "ops_impact_after_trigger_ms": ops_impact_after_trigger(ops_captures.get(shot.get("shot_number"))),
                    "leave_speed_mps": fire.get("leave_speed_mps") or None,
                }
            )
        for reject in pending_rejects:
            # The entry is written about 2.5 s after the fire (OPS read-out and the decision).
            when = datetime.fromisoformat(reject["ts"]) - timedelta(seconds=2.5)
            triggers.append(
                {**common, "of_kind": "rejected", "of_time_local": when, "reject_reason": reject.get("reason")}
            )
    triggers.sort(key=lambda t: t["of_time_local"])
    return triggers


def to_utc(local):
    return (local - timedelta(hours=PI_UTC_OFFSET_H)).replace(tzinfo=timezone.utc)


def pair(trackman, triggers, offset_s, tolerance_s):
    """Greedy one-to-one pairing; offset_s is TrackMan time minus Pi time."""
    pairs, used = {}, set()
    candidates = []
    for ti, tm in enumerate(trackman):
        for oi, of in enumerate(triggers):
            dt = (tm["tm_time_utc"] - to_utc(of["of_time_local"])).total_seconds() - offset_s
            if abs(dt) <= tolerance_s:
                candidates.append((abs(dt), ti, oi, dt))
    for _, ti, oi, dt in sorted(candidates):
        if ti in pairs or oi in used:
            continue
        pairs[ti] = (oi, dt)
        used.add(oi)
    return pairs


def estimate_offset(trackman, triggers):
    shots = [t for t in triggers if t["of_kind"] == "shot"]
    best = (0, 0.0)
    for tenth in range(-9000, 9001, 5):
        offset = tenth / 10.0
        count = len(pair(trackman, shots, offset, 2.0))
        if count > best[0]:
            best = (count, offset)
    pairs = pair(trackman, shots, best[1], 2.0)
    residuals = [dt for _, dt in pairs.values()]
    return best[1] + statistics.median(residuals), best[0]


def add_trigger_timing(rows):
    """How much earlier than usual the trigger came, measured against TrackMan's shot time.

    Uses the Pi's trigger time (``trigger_timestamp`` of the capture), not the shot's log
    time. The two clocks drift apart by about 1 ms a minute, so the usual gap is a straight
    line fitted through the shots on which the board saw the ball leave.
    """
    paired = [r for r in rows if r.get("of_kind") == "shot" and r.get("tm_shot") and r.get("trigger_epoch")]
    for row in paired:
        tm_epoch = datetime.fromisoformat(row["tm_time_utc"]).timestamp()
        row["_gap"] = tm_epoch - row["trigger_epoch"]
    reference = [r for r in paired if r.get("no_ball") is False]
    if len(reference) < 3:
        return
    xs = [r["trigger_epoch"] for r in reference]
    ys = [r["_gap"] for r in reference]
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    for row in paired:
        early_ms = (row["_gap"] - (my + slope * (row["trigger_epoch"] - mx))) * 1000.0
        row["trigger_early_ms"] = round(early_ms, 1)
        if early_ms > 300:
            row["trigger_timing"] = "backswing"
        elif early_ms > 20:
            row["trigger_timing"] = "early"
        else:
            row["trigger_timing"] = "on_time"


def describe(values):
    values = [v for v in values if v is not None]
    if not values:
        return "n=0"
    med = statistics.median(values)
    sd = statistics.pstdev(values) if len(values) > 1 else 0.0
    mae = statistics.fmean(abs(v) for v in values)
    return f"n={len(values)} median {med:+.1f} sd {sd:.1f} mean|err| {mae:.1f}"


def main():
    folder, trackman_csv, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    trackman = load_trackman(trackman_csv)
    triggers = load_openflight(folder)
    offset, matched = estimate_offset(trackman, triggers)
    pairs = pair(trackman, triggers, offset, PAIR_TOLERANCE_S)
    by_trigger = {oi: (ti, dt) for ti, (oi, dt) in pairs.items()}

    rows = []
    for oi, of in enumerate(triggers):
        row = dict(of)
        row["of_time_local"] = of["of_time_local"].isoformat(timespec="milliseconds")
        if oi in by_trigger:
            ti, dt = by_trigger[oi]
            tm = dict(trackman[ti])
            tm["tm_time_utc"] = tm["tm_time_utc"].isoformat(timespec="milliseconds")
            row.update(tm)
            row["pair_dt_s"] = round(dt, 2)
        row["sort_utc"] = to_utc(of["of_time_local"]) + timedelta(seconds=offset)
        rows.append(row)
    for ti, tm in enumerate(trackman):
        if ti in pairs:
            continue
        row = dict(tm)
        row["sort_utc"] = tm["tm_time_utc"]
        row["tm_time_utc"] = tm["tm_time_utc"].isoformat(timespec="milliseconds")
        row["of_kind"] = "none"
        # Which OpenFlight session was running at that moment, if any.
        pi_local = tm["tm_time_utc"].replace(tzinfo=None) + timedelta(hours=PI_UTC_OFFSET_H) - timedelta(seconds=offset)
        row["of_time_local"] = pi_local.isoformat(timespec="milliseconds") + " (TrackMan time on the Pi clock)"
        rows.append(row)
    rows.sort(key=lambda r: r["sort_utc"])

    def diff(row, a, b):
        if row.get(a) is None or row.get(b) is None:
            return None
        return row[a] - row[b]

    for row in rows:
        row["ball_err_mph"] = diff(row, "ops_ball_mph", "tm_ball_mph")
        row["club_err_mph"] = diff(row, "ops_club_mph", "tm_club_mph")
        row["pi_vla_err_deg"] = diff(row, "pi_vla_deg", "tm_vla_deg")
        row["board_vla_err_deg"] = diff(row, "board_vla_deg", "tm_vla_deg")
        row["board_ball_err_mph"] = diff(row, "board_ball_mph", "tm_ball_mph")
        row["line_err_mph"] = diff(row, "line_speed_mph", "tm_ball_mph")
        row["spin_err_rpm"] = diff(row, "ops_spin_rpm", "tm_backspin_rpm")

    add_trigger_timing(rows)

    columns = [
        "session", "tee_m", "self_trigger", "of_kind", "of_shot", "of_time_local", "of_club", "dump",
        "tm_shot", "tm_time_utc", "tm_club", "pair_dt_s", "trigger_early_ms", "trigger_timing",
        "ops_impact_after_trigger_ms",
        "ops_ball_mph", "tm_ball_mph", "ball_err_mph", "ops_ball_raw_mph",
        "ops_club_mph", "tm_club_mph", "club_err_mph", "tm_club_speed_source", "tm_smash",
        "shown_vla_deg", "shown_vla_source", "pi_status", "pi_vla_deg", "tm_vla_deg", "pi_vla_err_deg",
        "pi_hla_deg", "tm_hla_deg", "pi_track_speed_mph",
        "board_verdict", "board_club_points", "board_ball_points", "board_ball_mph", "board_ball_usable",
        "board_ball_err_mph", "board_club_mph", "board_club_usable", "board_smash",
        "board_vla_deg", "board_vla_usable", "board_vla_err_deg", "board_hla_deg", "board_hla_usable",
        "fire_source", "fire_cause", "fire_club_points", "no_ball", "no_ball_score_db", "line_why", "line_points",
        "line_speed_mph", "line_err_mph", "launch_replaced",
        "ops_spin_rpm", "tm_backspin_rpm", "spin_err_rpm", "of_carry_yd", "tm_carry_yd",
        "tm_attack_deg", "tm_club_path_deg", "tilt_deg", "reject_reason",
    ]
    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, "shots_vs_trackman_2026-12-25.csv")
    with open(csv_path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()})

    lines = []
    out = lines.append
    out(f"TrackMan shots: {len(trackman)}; OpenFlight shots: {sum(t['of_kind'] == 'shot' for t in triggers)}; "
        f"rejected triggers: {sum(t['of_kind'] == 'rejected' for t in triggers)}")
    out(f"Clock: TrackMan (UTC) minus Pi (CET, taken as UTC+{PI_UTC_OFFSET_H}) = {offset:+.1f} s, from {matched} shots within 2 s")
    paired_shots = [r for r in rows if r.get("of_kind") == "shot" and r.get("tm_shot")]
    out(f"Paired: {len(paired_shots)} shots, plus {sum(1 for r in rows if r.get('of_kind') == 'rejected' and r.get('tm_shot'))} "
        f"TrackMan shots whose trigger was rejected; TrackMan shots with no trigger: {sum(r['of_kind'] == 'none' for r in rows)}; "
        f"OpenFlight shots with no TrackMan shot: {sum(1 for r in rows if r.get('of_kind') == 'shot' and not r.get('tm_shot'))}")

    def block_key(row):
        return (row.get("session") or "-", row.get("tm_club") or row.get("of_club") or "-")

    blocks = {}
    for row in rows:
        if row.get("session"):
            blocks.setdefault(block_key(row), []).append(row)
    for (session, club), members in blocks.items():
        shots = [r for r in members if r["of_kind"] == "shot"]
        paired = [r for r in shots if r.get("tm_shot")]
        if not shots and not any(r.get("tm_shot") for r in members):
            continue
        first = members[0]
        out("")
        out(f"== {session}  club {club}  tee {first.get('tee_m')} m  {first.get('self_trigger')}")
        out(f"  OpenFlight shots {len(shots)}, paired with TrackMan {len(paired)}, "
            f"rejected triggers on a TrackMan shot {sum(1 for r in members if r['of_kind'] == 'rejected' and r.get('tm_shot'))}, "
            f"other rejected {sum(1 for r in members if r['of_kind'] == 'rejected' and not r.get('tm_shot'))}")
        if not paired:
            continue
        good = [r for r in paired if abs(r["ball_err_mph"]) <= 0.1 * r["tm_ball_mph"]]
        out(f"  OPS ball speed within 10% of TrackMan: {len(good)} of {len(paired)}; error on those (mph): "
            + describe([r["ball_err_mph"] for r in good]))
        out("  OPS club speed error on those (mph): " + describe([r["club_err_mph"] for r in good]))
        out(f"  OPS club speed within 5 mph: {sum(1 for r in good if r['club_err_mph'] is not None and abs(r['club_err_mph']) <= 5)} of {len(good)}")
        shown = [r for r in paired if str(r.get("pi_status", "")).startswith("accepted") and r.get("pi_vla_deg") is not None]
        errs = [r["pi_vla_err_deg"] for r in shown]
        out(f"  Pi LCMF vertical launch shown on {len(shown)} of {len(paired)}; error (deg): " + describe(errs)
            + f"; within 2 deg {sum(abs(e) <= 2 for e in errs)}, over 5 deg {sum(abs(e) > 5 for e in errs)}")
        board = [r for r in paired if r.get("board_vla_usable")]
        out(f"  Board vertical launch usable on {len(board)} of {len(paired)}; error (deg): "
            + describe([r["board_vla_err_deg"] for r in board]))
        board_ball = [r for r in paired if r.get("board_ball_usable")]
        out(f"  Board ball speed usable on {len(board_ball)} of {len(paired)}; error (mph): "
            + describe([r["board_ball_err_mph"] for r in board_ball]))
        with_value = [r for r in paired if r.get("board_ball_mph") is not None]
        close = [r for r in with_value if abs(r["board_ball_err_mph"]) <= 0.1 * r["tm_ball_mph"]]
        out(f"  Board ball speed reported on {len(with_value)}, within 10% of TrackMan on {len(close)}")
        lined = [r for r in paired if r.get("line_speed_mph")]
        close_line = [r for r in lined if abs(r["line_err_mph"]) <= 0.1 * r["tm_ball_mph"]]
        out(f"  Outward line found on {len(lined)} of {len(paired)}, within 10% of TrackMan's ball speed on {len(close_line)}; "
            f"error on those (mph): " + describe([r["line_err_mph"] for r in close_line]))
        out(f"  Board said no ball on {sum(1 for r in paired if r.get('no_ball'))} of {len(paired)} TrackMan shots; "
            f"fired on the leave rule on {sum(1 for r in paired if r.get('fire_source') == 'leave')}")
        out(f"  Board verdict: " + ", ".join(
            f"{name} {sum(1 for r in paired if r.get('board_verdict') == name)}" for name in ("valid", "partial", "invalid")))
        out("  Spin error (rpm): " + describe([r["spin_err_rpm"] for r in good]))
        out("  Trigger timing: " + ", ".join(
            f"{name} {sum(1 for r in paired if r.get('trigger_timing') == name)}" for name in ("on_time", "early", "backswing")))
    timed = [r for r in paired_shots if r.get("trigger_timing")]
    out("")
    out("Trigger timing against TrackMan's shot time, all paired shots:")
    for name in ("on_time", "early", "backswing"):
        members = [r for r in timed if r["trigger_timing"] == name]
        if not members:
            continue
        early = [r["trigger_early_ms"] for r in members]
        ball_ok = sum(1 for r in members if abs(r["ball_err_mph"]) <= 0.1 * r["tm_ball_mph"])
        out(f"  {name}: {len(members)} shots, {min(early):+.0f} to {max(early):+.0f} ms early (median {statistics.median(early):+.0f}); "
            f"OPS ball speed within 10% on {ball_ok}; board said no ball on {sum(1 for r in members if r.get('no_ball'))}; "
            f"Pi angle shown on {sum(1 for r in members if str(r.get('pi_status', '')).startswith('accepted'))}; "
            f"leave-rule fires {sum(1 for r in members if r.get('fire_source') == 'leave')}")
        ops = [r["ops_impact_after_trigger_ms"] for r in members if r.get("ops_impact_after_trigger_ms") is not None]
        if ops:
            out(f"    OPS buffer, impact after the trigger on {len(ops)} of them: {min(ops):+.0f} to {max(ops):+.0f} ms "
                f"(median {statistics.median(ops):+.0f})")
    unpaired_tm = [r for r in rows if r["of_kind"] == "none"]
    if unpaired_tm:
        out("")
        out("TrackMan shots with no OpenFlight trigger (Pi clock): "
            + ", ".join(f"#{r['tm_shot']} {r['of_time_local'][11:19]} {r['tm_club']}" for r in unpaired_tm))
    unpaired_of = [r for r in rows if r.get("of_kind") == "shot" and not r.get("tm_shot")]
    if unpaired_of:
        out("")
        out("OpenFlight shots with no TrackMan shot: "
            + ", ".join(f"{r['session'][17:23]}#{r['of_shot']} {r['of_time_local'][11:19]} {r['ops_ball_mph']:.0f} mph" for r in unpaired_of))
    text = "\n".join(lines) + "\n"
    with open(os.path.join(out_dir, "summary_2026-12-25.txt"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(text)


if __name__ == "__main__":
    main()
