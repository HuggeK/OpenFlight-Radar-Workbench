# Cobae's garage session, 2026-12-15, tee 1.70 m: what the 17 captures show

Analysis of the session Cobae shared in open-flight/openflight #383 (release `cprox-2026-12-15` on
Cobae/openflight, `2026-12-15_tee-1.70m.zip`). Written 2026-12-25 from the files in the zip only.

## Setup (from his notes and the session log)

- IWR firmware 1.0.6 (`fee8a499`), kiosk on `feat/iwr-self-trigger` @ `41458528`, OPS243-A 1.3.2.
- Tee 1.702 m (tape), array depth 0.006 m, radar height 0.054 m, ball height 0.0445 m, net 4.572 m,
  tilt 8.49 deg flag + inclinometer (effective 9.43-9.57 deg per capture). Reference calibration,
  no range correction, ball detector off.
- Self-trigger `triggerCfg 38 3.0 1` (tee bin 38, SNR 3), tee band 6 bins, `--iwr6843-no-ball-practice` on.
- One club (9-iron), one golfer, garage, rubber flooring. No reference launch monitor.
- 24 swings in his notes: 3 waggles, 5 practice swings at the tee, 16 real shots. 4 of the 21
  non-waggle swings did not trigger (P2, S12, S14, S15). 17 captures: Rec 1-4 practice swings
  (P1, P3, P4, P5), Rec 5-17 labelled as real shots (S1-S11, S13, S16).

## What was run

All against upstream `feat/iwr-self-trigger` @ `ecccd8e2`, on Windows, firmware C compiled by the
branch's own replay (`zig cc`). Scripts are in `scripts/`; each takes its inputs as arguments.

| Step | Script | Output |
|---|---|---|
| Join notes labels with the session log | `scripts/per_capture.py` | `data/per_capture.csv` |
| Resting-ball range per dump | branch `scripts/analysis/tee_range_offset.py`, tape 1.702, depth 0.006, with and without `--no-angle-gate` | `data/tee_range_offset_*.txt` |
| Firmware replay of every dump (trigger, tracks, ball search, compiled `l3_outward.c`), plus the trigger at SNR 1, 2, 3, 6 | `scripts/replay_all.py`, `scripts/compare_replay.py` | `data/replay.json`, `data/board_vs_replay.csv` |
| What the outward line sits on (energy grid, line cells, Doppler) | `scripts/outward_grid.py` | `data/outward_grid.txt`, `data/outward_lines.json` |
| OPS raw I/Q and the IWR pre-impact frames | `scripts/ops_and_approach.py` | `data/ops_and_approach.json` |
| Line search with a tee-crossing-time condition (experiment) | `scripts/line_experiment.py` | `data/line_experiment.csv` |
| Counts quoted below | `scripts/summary.py` | `data/summary.json` |

Terms, from the branch source:

- No-ball verdict (`l3_outward.c`): after the result, the board searches the frozen frames'
  moving-energy grid for a line that starts 1-8 bins past the tee, moves outward at 10-90 m/s and
  reaches 1.0 m past the tee. Score = the line's median excess in dB over each bin's own median.
  Under 3.0 dB is `no_ball`.
- `line_why` (`l3_ball_line.h`, defaults in `l3_ball_line.c`): `none` not judged; `few` under 6 points;
  `incoherent` the points do not share a Doppler (needs 4 points and 60 %); `offset` their Doppler is
  more than 4.5 m/s from the line's range rate; `live` one mover, the live launch stays; `adopt` one
  mover, it replaces the live launch.
- Kiosk rule (`outward_line.py`, `server.py`): a shot is marked a practice swing only if the board
  says `no_ball` AND the OPS ball does not "fit" (fits = under 15 m/s, or ball/club between 1.0 and 2.4).

## Findings

1. **Rec 7 ("S3, OPS read 24.8 mph - wrong") is not a capture of the shot.** Facts: its OPS raw I/Q
   spans 1625-2440 (I) and 1688-2339 (Q), RMS 164, and no window holds a fast outbound peak (0 of 61).
   The other 16 captures all reach both ADC rails (4 and 4090, 225-453 samples at a rail), RMS
   896-1138, 26-41 of 61 windows with a fast outbound peak. In the IWR dump 3 cells exceed 10 dB
   (26-59 in the others) and the only thing in the trigger region is a weak return drifting from
   bin 31 to 34 over 20 ms (about 7 m/s, the same speed class as the OPS's 19.2 mph ball / 15.7 mph
   club). The board built a 3-point club track from it (bins 33.2, 35.1, 36.6) and fired
   `range/crossing`. So the OPS number is a correct reading of a slow movement, and the board's
   `no_ball` (0.69 dB) is correct for what was captured. Inference, not shown by the data: the fire
   was on a movement toward the ball before the swing (address or waggle), and the real swing fell
   in the time the board was saving this capture (dump 7.27 s; the capture was logged 7.7 s after
   the trigger). The camera clip for Rec 7 would settle it; it is not in the zip.

2. **The practice-swing filter could not have rejected any of the 4 practice swings, on either
   half.** Board: `no_ball` false on 4 of 4, scores 10.8-17.3 dB, as high as the 12 real shots
   (5.8-12.9 dB). OPS fallback: `ops_ball_fits` is true on 17 of 17, because on a practice swing the
   OPS reports a "ball" 8-14 % faster than its club (raw ball/club 1.08-1.14), inside the 1.0-2.4
   window. Real shots here read 1.11-1.32, so the windows overlap. Rec 7 also "fits" (ball under
   15 m/s) and was shown as a 24.8 mph shot.

3. **What the practice swings' outward line consists of.** On all 4 the line starts 12-18 ms after
   the fire, 5-8 bins past the tee, at 2.2-3.0 bins/frame (117-159 mph, against 55-63 mph OPS "ball"
   and 50-58 mph club). In the grids (`data/outward_grid.txt`) the line joins two things: a strong
   moving return at bins 46-50 from about +12 to +22 ms, and a return at bins 58-61 at +28 to +30 ms.
   The far cells' lag-1 Doppler reads +5.2 to +6.8 m/s (aliased over an 18 m/s span), i.e.
   23-25 m/s with one wrap: the club's speed class, not the line's 52-71 m/s. The capture window
   moves out at frame 20 (bins under 58 are no longer covered); on 3 of 4 the line has no data in
   frames 20-21 and the two parts are joined across that gap. Inference: both parts
   are the follow-through (club head and/or shaft; range-time alone cannot say which). The Doppler
   check then calls all 4 `few` (3-5 points, 0 coherent), but that check only decides whether the
   line replaces the launch; it does not feed `no_ball`.

4. **The same chord effect explains `offset` and `incoherent` on real shots.** The strong return at
   7-12 bins past the tee, +12 to +22 ms, is in 11 of 17 captures (3 or more of those 6 frames over
   10 dB), real shots included. The best-scoring line often starts on it (or on the club right after
   impact) and ends on the ball's far track, so it is steeper than the ball:
   - `offset` (Rec 10, 14, 17): the line's Doppler speed is within 0.5-1.1 mph of the OPS ball speed,
     i.e. it is the ball, but its fitted range rate is 6.1-7.2 m/s higher than its Doppler (replay),
     over the 4.5 m/s limit. All 3 were rejected for the slope, not for the speed.
   - `incoherent` (Rec 8, 9, 11, 13): line speed 34-82 mph over the OPS; lines start at +12 to +18 ms
     at 2.8-3.8 bins/frame.
   - `live`/`adopt` (Rec 5, 12, 15): within 0.3-0.8 mph of the OPS.
   So on 6 of 12 real shots the line's Doppler speed matches the OPS within 1.1 mph, and the launch
   was replaced on 2.

5. **A tee-crossing-time condition does not separate practice swings (negative result).** Requiring
   the line, traced back, to cross the tee bin within 1 frame of the board's own predicted impact
   still gives 7.8-10.4 dB on the 4 practice swings (lines at 75-96 mph: the club's own outward
   motion counts as a 10-90 m/s line) against 6.9-12.9 dB on 11 real shots and 1.2 dB on Rec 6.
   In this set Doppler coherence separates better: 0 coherent points on 4 of 4 practice swings, but
   also on 4 of 12 real shots (Rec 6, 9, 13, 16), so it is not enough alone either.

6. **Rec 6 (heel mishit) fired early on the leave rule.** The board fired `leave/none` while the
   club was near bin 30 (8 bins short of the tee); the first strong return past the tee appears
   12 ms after the fire. During the fire frames there is only a weak return at bin 43 (3-6 dB).
   The late impact leaves about 9 frames of flight, which fits its low score (5.8 dB), `few` line
   and single-channel Pi angle (2.5 deg). The replay fires its leave rule 11 frames later than the
   board did, so the replay does not reproduce this fire.

7. **Replay against the board.** No-ball verdict: same on 17 of 17, score within 0.02 dB and the
   same line on 17 of 17 (Rec 1-4 and Rec 7 included). `line_why`: 16 of 17, points and coherent
   counts 17 of 17 (Rec 15: board `adopt`, replay `live`). Fire: same rule on 17 of 17; the replay
   fires at dump frame 7 on 15, frame 6 on Rec 15, frame 19 on Rec 6, where the board's fire is
   frame 8 by construction. Live ball tracker: the replay's ball speed equals the board's within
   2 mph on 9 captures, differs or is missing on 5 (Rec 1, 3, 6, 10, 17), and neither has one on 3.

8. **Trigger at other SNR (replay, with the board's own floor).** SNR 1: 15 of 17 fire at the same
   frame as SNR 3, 2 one frame later (Rec 9, 13). SNR 2: 16 of 17, 1 one frame later (Rec 9).
   SNR 6: 16 of 17 at the same frame; Rec 7, the false fire, does not fire. Limits: a dump holds
   16 ms before the fire, so this cannot show fires a lower SNR would have added earlier or between
   captures, nor whether it would have caught the 3 thin shots that did not trigger.

9. **Resting ball (`tee_range_offset.py`).** Tape + depth is bin 36; the kiosk aimed at bin 38.
   - With the angle gate: 7 of 17 found (0 of 4 practice swings, 7 of 13 shots), bins 38.8-43.1,
     median 41.2 (+0.222 m past tape + depth). All 7 sit 0.09-0.23 m to the side and 0.18-0.23 m
     above the floor, not where a ball 0.0445 m up on the line is.
   - Without it (as Cobae ran it): 17 of 17 "found", including the 4 practice swings (ratios 60-208)
     and Rec 7 (ratio 888), against 4.7-34 on the other shots. 6 land at bins 36.9-39.1
     (+0.9 to +3.1 bins), 11 at 41.2-43.9 (+5.2 to +7.9), and 7 of those are at 43.7-43.9, the edge
     of the searched span (44).
   - The split matches Cobae's note (2 of 5 near the tape, 3 of 5 at +5 to +8 bins). But the method
     returns its strongest peaks on captures where no ball left the tee, so on these dumps it is
     measuring something other than the ball (assuming no ball was teed for the practice swings;
     the notes do not say). This set does not establish the resting-ball range.

10. **Board onboard result.** 0 valid, 10 partial, 7 invalid of 17 (12 real shots: 8 partial,
    4 invalid). Ball speed within 1 mph of the OPS on 6 of 12 real shots (Rec 5, 8, 10, 11, 12, 15),
    off by 38-86 mph on 5 (Rec 6, 13, 14, 16, 17), missing on Rec 9. Vertical angle on 3 shots
    (8.7-9.9 deg; the Pi says 13.5, 17.8, 30.7 deg on the same shots), marked usable on 2.
    Horizontal angle -41.0 and -42.5 deg on Rec 5 and 11, both marked usable and not implausible
    (the limit is +/-45 deg); the shots went into a net and are described as pulled right and
    slightly left. Club speed 384 mph on Rec 10.

11. **Pi launch angle (LCMF v1).** A value on 12 of 12 real shots, 2.5-30.7 deg, median 17.0, one
    club. The two components differ by more than 5 deg on 6 of 12 (Rec 6, 11, 12, 13, 14, 15); the
    other 6 read 8.4-17.8 deg. It also returned an angle on 4 of 4 practice swings (9.1-13.9 deg,
    `accepted_ops_guided`, components within 0.3-5.4 deg), where there was no ball.

12. **Cost and dead time.** The verdict's `cost_us` is 173-182 ms on every capture. Each dump takes
    7.27-7.33 s to transfer and the capture is logged 7.7-10.5 s after the trigger; a false fire
    (finding 1) therefore costs the swing that follows. When the board re-arms within that time
    was not checked.

## Limits and what could not be run

- No reference launch monitor: no angle or speed here is checked against truth. "Matches the OPS"
  means the two radars agree, nothing more.
- 17 captures, one club, one golfer, one room. Counts are small (4 practice swings, 12 real shots).
- The swings that did not trigger (P2, S12, S14, S15, the 3 waggles) left no dump. Whether tee
  clutter, the rest bin or the SNR explains the three missed thin/low shots cannot be checked.
- No camera clips in the zip, so the Rec 7 inference and the identity of the returns in findings 3
  and 4 rest on range, time and Doppler only. `terminal_logs/run.log` holds two start-up lines.
- The replay starts the trigger from the floor in each dump's fire record and sees only the dump's
  24 frames (48 ms); see finding 8.
- Labels come from Cobae's notes; S16 for Rec 17 is his own guess from timing.
- Not looked into: why the board's live ball tracker and the replay disagree on 5 captures, and
  what the fire record's `max_stat` (Rec 7 has the lowest peak of the 17) is measured over.

## Files

- `data/per_capture.csv`: one row per capture; label, fire record, aim, no-ball verdict, line,
  OPS, Pi measurement, board onboard result, tilt.
- `data/board_vs_replay.csv`, `data/replay.json`: replay per dump, SNR sweep.
- `data/outward_grid.txt`, `data/outward_lines.json`: energy grids with line cells.
- `data/ops_and_approach.json`: OPS I/Q statistics, fire-record club points, pre-impact frames.
- `data/line_experiment.csv`: finding 5, plus trigger and logging times.
- `data/tee_range_offset_angle_gate.txt`, `data/tee_range_offset_no_angle_gate.txt`.
- `data/summary.json`: the counts quoted above.

To re-run: unzip the release into an empty folder, check out the branch at `ecccd8e2`, `uv sync`,
then from the checkout e.g.
`uv run python -I <report>/scripts/replay_all.py <unzipped>/iwr6843 <report>/data/replay.json`.
`per_capture.py` first, then `replay_all.py`, then the others (they read `replay.json`).
