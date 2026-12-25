# TrackMan studio session, 2026-12-25 (IWR firmware 1.0.6)

Recorded by HuggeK in an indoor TrackMan bay: 81 TrackMan shots with a 7-iron,
a driver and a sand wedge, against an OpenFlight unit running IWR6843 firmware
1.0.6 with the self-trigger and full captures (`--debug`).

## Files

The raw data (session logs, 108 `.l3dump` captures, kiosk logs, the TrackMan
export) is in the release
[`studio-trackman-2026-12-25`](https://github.com/HuggeK/OpenFlight-Radar-Workbench/releases/tag/studio-trackman-2026-12-25).
Here:

| Path | What |
|---|---|
| [`data/shots_vs_trackman_2026-12-25.csv`](data/shots_vs_trackman_2026-12-25.csv) | One row per OpenFlight trigger or TrackMan shot, paired |
| [`data/summary_2026-12-25.txt`](data/summary_2026-12-25.txt) | Per-block numbers behind the findings below |
| [`pair_trackman.py`](pair_trackman.py) | Script that made both (standard library only) |
| [`photos/`](photos/) | Three photos of the bay |

The camera clips (111 folders, 669 MB) are not published. The bay was too dark
for them: the kiosk withheld the camera analysis on every shot.

## Setup

![The bay: the unit on the floor beside the TrackMan, the ball on the mat](photos/setup_2026-12-25_2_unit_and_tee.webp)

- Raspberry Pi 5, branch `feat/iwr-self-trigger` at `ecccd8e2`.
- IWR6843 firmware 1.0.6 (`fee8a499b552`, built 2026-12-13), config
  `iwr6843_l3dump_wide_24f2ms_53bin_iq16_window_hann.cfg`.
- OPS243-A firmware 1.3.3, rolling buffer, transmit power level 3.
- Unit on the floor next to the TrackMan, pointing down the target line.
  Net 5.40 m from the enclosure front.
- Ball 1.80 m from the enclosure front, later 2.00 m (the ball was moved, not
  the unit). Ball centre 5.2 cm above the floor the unit stands on. The driver
  was hit off a tee without changing that setting.
- Not measured for this unit: radar height (launcher says 0.04 m), antenna
  array depth (default 27 mm), azimuth offset.
- Two golfers. The second one, with a slower swing, hit the last block
  (TrackMan club speed 75-85 mph against 101-114 mph before it).

## Sessions

Times are the Pi's clock, which ran 7 min 26 s behind TrackMan's.

| Session | Trigger | Tee | What happened |
|---|---|---|---|
| `141657` | SNR 1 | 1.8 m | 11 triggers in 2.5 minutes, all rejected. TrackMan shots 1-3 fall here |
| `141924` | SNR 3 | 1.8 m | One 7-iron shot (TrackMan 4), then an empty bay for 2 minutes: 0 triggers |
| `142342` | SNR 1 | 1.8 m | Empty bay, ball on the tee, 3 minutes: 14 triggers, all rejected |
| `142658` | SNR 3, ball detector on | 1.8 m | Empty bay, 80 s: 0 triggers |
| `142828` | SNR 3 | 1.8 m | 7-iron (shots 1-15), driver (16-25), sand wedge (26-39). TrackMan 5-55 |
| `145010` | SNR 3 | 2.0 m | Driver (shots 1-12, a second driver with a titanium head from shot 8). TrackMan 56-69 |
| `145840` | SNR 2 | 2.0 m | Empty bay 60 s: 0 triggers. Driver, second golfer (shots 1-15). TrackMan 70-81 |

TrackMan shot 56 is labelled Sand Wedge but is a driver (164 mph ball speed).

## Findings

Pairing: 62 OpenFlight shots matched a TrackMan shot by time. 10 more TrackMan
shots had a trigger that was rejected, 9 had no trigger, and 5 OpenFlight shots
have no TrackMan shot. "Right" below means within 10% of TrackMan.

1. **The trigger fired early on 24 of the 62 paired shots.** Measured against
   TrackMan's shot time, 38 triggers came within 20 ms of the usual moment,
   16 came 23-69 ms earlier and 8 came 0.77-0.92 s earlier, during the
   backswing. The OPS buffer says the same without TrackMan: it places impact
   25-51 ms after the trigger on the early ones (median 40 ms), against a
   median of 2 ms on the on-time ones.
   - On the 16 early ones the OPS still had the ball (12 right), but the board
     said "no ball" on all 16 and the Pi showed a launch angle on one. The
     capture window is 48 ms long, so the ball had probably not left yet when
     it ended.
   - On the 8 backswing ones nothing was right: the OPS read 20-60 mph.
   - 15 of the 16 fires on the `leave` rule were early or in the backswing.
     That rule is meant to fire about two frames after the ball has left.
2. **Shots were lost.** In the main 1.8 m session TrackMan saw 51 shots:
   38 became OpenFlight shots, 7 had a rejected trigger and 6 had no trigger.
   At least three of the missing ones came within 10 s of a previous trigger,
   while the unit was still reading that capture back.
3. **OPS ball speed is good when the trigger is on time**, except on the driver.
   7-iron: 10 of 10 right, median error -0.2 mph, worst 1.2 mph. Sand wedge:
   6 of 6, worst 0.8 mph. Driver: 13 of 22 right.
4. **The driver misreads are not a trigger problem.** Nine shots with an
   on-time trigger read low, all with a driver, and five of them read 47-53%
   of TrackMan's speed. Moving the ball from 1.8 m to 2.0 m did not change it.
5. **OPS club speed is off by a different amount per club:** 7-iron 6.4 mph
   low (sd 1.5), sand wedge 5.8 mph high (sd 2.8), driver 28 mph low (sd 10.7).
6. **Pi launch angle (LCMF-v1):** 7-iron 5.4° low on 10 shots with little
   scatter (sd 1.8°). Sand wedge median 1.5° high on 6 shots, sd 4.2°. Driver
   unusable: 11 shots, 2° low to 31° high, against TrackMan launches of 1-8°.
7. **The board's own result was never `valid`** and its launch angle was usable
   once (7.4° against TrackMan's 18.0°). The no-ball verdict called 27 of the
   62 real shots "no ball": the 24 early ones and 3 others.
8. **Self-trigger SNR 1 fires on its own in this bay:** 14 triggers in
   3 minutes with nobody there. SNR 2 and SNR 3 gave 0 in their empty-bay
   minutes. The SNR 2 block had another golfer, so it does not compare SNR 2
   with SNR 3 on shots.
9. **The ball detector did not find the ball.** In its 80 s run it reported
   locks at bins 32 to 72 and never stayed on the tee's bin 41.
10. **The OPS signal clips.** The kiosk repaired clipped I/Q samples on 61 of
    the 67 shots (median 1% of samples, up to 38%).
11. **Spin does not follow TrackMan:** mean error about 2,400 rpm on the 7-iron
    and 7,000 rpm high on the driver.

## Open points

- Five OpenFlight shots have no TrackMan shot: shot 25 of `142828` (36 mph)
  and shots 3, 5, 7, 9 of `145840` (72-79 mph). It was not written down
  whether those were swings without a ball or shots TrackMan missed.
- No practice-swing block was recorded, so this set says nothing about
  non-shots except the empty-bay minutes.
- Around the twelfth 7-iron shot the placement was corrected after a look at
  the camera picture. What moved, and on exactly which shot, was not recorded;
  nothing in the radar numbers changes there.
- The time of a rejected trigger is taken from its log entry and is good to
  about a second.

## Re-running the analysis

From the unzipped release:

```bash
python pair_trackman.py 2026-12-25 trackman/swingsync-2026-12-25.csv data
```

In the paired table, `trigger_early_ms` is how much earlier than usual the
trigger came against TrackMan's shot time, and `ops_impact_after_trigger_ms`
is where the OPS saw the club give way to the ball in its own buffer.
