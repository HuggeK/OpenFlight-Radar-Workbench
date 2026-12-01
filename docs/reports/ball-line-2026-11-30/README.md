# IWR ball tracking: why it follows the club, and a fix, 2026-11-30

The board's ball direction fit never gave a launch angle on any recorded IWR
dump. This report finds why, tests four fixes in the replay (the firmware C
compiled for a PC, `openflight.iwr6843.firmware_replay`), and builds the best
one into the firmware source as `l3_ball_line`.

Firmware: [`HuggeK/openflight@feat/iwr-ball-fit-edge-and-heights`](https://github.com/HuggeK/openflight/tree/feat/iwr-ball-fit-edge-and-heights)
(commit [`5d0a2a1`](https://github.com/HuggeK/openflight/commit/5d0a2a1), on top of
`feat/iwr-self-trigger` `ceeecbd`, the 1.0.4 source).

## Data

The 86 real shots of the [trigger replay](../trigger-replay-2026-11-30/README.md)
that have a true ball speed: Hugo's 60 from 2026-11-01 (TrackMan), Robin's 17
from 2026-11-21 (TrackMan), 5 from 2026-11-22 (Toptracer) and 4 from
2026-11-25 (TrackMan). All 16-bit, 24 frames at 2 ms. Each board's
calibration is applied. A ball track counts as right when its range rate is
within 20% of the true radial speed (ball speed × cos VLA).

## 1. The board's ball tracker follows the club

| | Shots where the track's speed is right (of 86) |
| --- | --- |
| Board ball tracker, live settings | **9** |
| Best of the existing settings (hypotheses, band 6, min departure 20 m/s, max deceleration, corridor, gate 3, origin window 16 bins, hypothesis spawn 0.75 m) | 12 |

It follows the ball for 2-3 frames at most, then a slow target around 2.1 m:
the median track runs at 0.28 of the ball's speed and covers 0.27 m.

**Why**, frame by frame:

- The ball only shows up as its own target about **10 bins (0.47 m) past the
  tee**. Until then its echo merges with the club's.
- The tracker looks for the ball within **8 bins** of the tee and takes the
  **most confident** target there. That is the club: the clubhead is the
  stronger echo, and its follow-through stays within ~0.47 m of the tee.
- From then on its 6-bin gate follows that slow prediction and never reaches
  the ball.

The ball itself is plainly in the data: a straight line in (time, range),
about 2 bins a frame for a 50 m/s ball, with a **constant aliased Doppler**
(about −3.5 m/s for 48 m/s, wrapped into the IWR's ±9 m/s).

**On Hugo's 2026-11-01 dumps the ball is often already 0.5-1.4 m out when the
replayed trigger fires.** Its line crosses the tee 13-29 ms earlier, so the
dump starts at or after impact. On Robin's dumps the ball leaves the tee within
±5 ms of the fire. This corrects the trigger replay's result 1 for Hugo's shots
(see the note there).

### How late the IWR self-trigger fired

The ball's line gives the impact time (its tee crossing), so each dump's live
fire (its freeze frame) can be timed against it, on the shots with a
right-speed line:

| | Shots | Live fire after impact, median | 10-90% |
| --- | --- | --- | --- |
| Hugo, 2026-11-01 (IWR self-trigger) | 41 | **+24 ms** | +18 to +34 ms |
| Robin, 2026-11-21/22/25 | 17 | +3 ms | 0 to +12 ms |

Hugo's dumps keep 18 ms before the fire, so on most of them the impact itself
is not in the dump, and with the post-impact window ending at bin 82 (3.85 m)
the ball leaves it after a few frames. Why the same firmware fired late on
Hugo's setup is open: the dumps do not say which rule fired (hence the fire
record), and the configured tee (bin 34, 1.59 m) may not have been where the
ball sat (the static returns left after the shot sit around bin 38 on Hugo's
dumps, 2 bins beyond the watched bin; on Robin's around bin 40, 2 bins short
of his). Checking the tee with the IWR's own ball range is in the next session
plan (step 7b).

## 2. The fix: find the ball as a straight line

`l3_ball_line` looks at every target after the fire at once instead of frame
by frame:

1. Each pair of targets 1-4 frames apart proposes a line.
2. The line is kept when it is a ball's speed (15-90 m/s), it comes from the
   tee (it crosses the tee before its points, at most 40 ms before the first
   frame, for late fires), its points agree in Doppler (±1.5 m/s, wrapped), and
   **one point is 12 bins (0.56 m) past the tee**, where the club never gets.
3. Points within 1 bin of the line, one per frame, join it. The line with the
   most points wins.

| | Right speed (of 86) | Wrong target |
| --- | --- | --- |
| Board ball tracker | 9 | most of the rest |
| **Line search** | **50** (Hugo 34, Robin 16) | **2** |

The four fixes, each switched off inside the line search:

| Fix | Off: right / wrong | What it does |
| --- | --- | --- |
| 1. Speed check (min 15 m/s) | 50 / 2 | nothing on top of 3 |
| 2. Doppler agreement | 52 / 5 | stops 3 wrong picks |
| 3. Keep the club out (the 0.56 m rule) | 49 / 9 | stops 7 wrong picks |
| Tee window 10 ms instead of 40 ms | 25 / 4 | late fires need the wide window |
| 4. The line search itself | – | 9 → 50 |

### On sound-triggered dumps, and the misses

The 71 sound-triggered dumps in `tests/radar/recordings` (2026-08 and
2026-09, 3 ms frames) have hand-reviewed ball points. A track is right when it
covers at least half of the labelled points within 1 bin and at least 70% of
its points are labelled ones. Searching from each dump's freeze frame (the
sound trigger's impact):

| | Right (of 71) | Wrong | None |
| --- | --- | --- | --- |
| Board ball tracker | 25 | 24 | 22 |
| **Line search** | **65** | 3 | 3 |

So when the capture starts at impact, the line search finds the ball on 92%
of shots. The IWR self-trigger shots score lower because of the data, not the
search:

| Why the line search missed (of the 86 self-trigger shots) | Hugo | Robin |
| --- | --- | --- |
| The replay's trigger never fired, so the search never started | 16 | 3 |
| No line: the ball left the dump's range window early (late dumps) or never separated from the club (slow chips) | 8 | 7 |
| Wrong line | 2 | 0 |

Arming the search at the board's own (live) fire instead of the replay's
gives **55 right, 3 wrong**. A speed prior, as a good OPS reading would give
(the line's speed within ±15% of the true speed, 4 points, 6 bins of reach),
gives **58 right, 1 wrong**.

## 3. Launch angles: not good enough yet

Each line point's angles from the board's own estimator (`l3_angle_estimate`,
the line's speed resolving the TDM alias), then the board's tee-anchored
direction fit. Against TrackMan on 2026-11-01, shots with a right-speed line:

| Position | Shots | HLA error, mean / sd | VLA error, mean / sd | Fit's own 1σ, HLA / VLA |
| --- | --- | --- | --- | --- |
| R (right side) | 18 | +3.5° / 6.5° | +2.4° / 2.0° | 4.1° / 3.7° |
| L (beside TrackMan) | 16 | +9.4° / 11.3° | +3.9° / 3.8° | 8.8° / 7.3° |

The fit marks all of them `uncertain` (its 1σ is over its 3° limit), so none
would be published. For comparison, the Pi's LCMF got HLA +2.5° / 3.3° at R
given TrackMan's speed. **With tracking fixed, the per-point angles are now the
limit.** That is why the line search is in the host build and the replay only,
not wired into the board.

## Next

1. The board's per-point angles on a moving ball: why they scatter 2× the Pi's
   (single-frame estimate vs the Pi's 8-frame coherent one, element
   calibration, SNR of the far points).
2. Then wire the line search on the board: it needs the post-impact targets
   kept until RESULT (~3 KB for 33 frames × 6 targets) and angles for the
   chosen points from the retained frames.
3. Fix the late dumps: the IWR dump should start before impact.

## Re-running

From an `openflight` checkout of the branch above, with the two releases
unpacked under one folder (`nov01/x/...` and `robrel_zip/x/...`):

```bash
export TRIGSIM_DATA=/path/to/that/folder
uv run python <this folder>/scripts/balltrack.py   # the board's ball tracker
uv run python <this folder>/scripts/linec.py       # the line search
uv run python <this folder>/scripts/angles.py      # its angles vs TrackMan
uv run python <this folder>/scripts/ablate.py      # each rule switched off
uv run python <this folder>/scripts/sound.py --force    # sound-triggered labelled dumps
uv run python <this folder>/scripts/misses.py      # why each miss
uv run python <this folder>/scripts/prior.py       # live fire, speed prior
uv run python <this folder>/scripts/diag.py 113250_331 x 10   # one shot, frame by frame
```

`data/` holds the results per shot.
