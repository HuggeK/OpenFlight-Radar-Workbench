# IWR self-trigger replay, 2026-11-30

Every labelled IWR trigger we have was replayed through the board's own trigger,
club-track and impact code (the firmware C, compiled for the host by
`openflight.iwr6843.firmware_replay`, branch `feat/iwr-self-trigger` at
`ceeecbd`, the same firmware source as the 1.0.4 image). Then the trigger settings were changed one at a
time, and in a few combinations, to see which keep the real shots and drop
the false triggers.

## Data

159 IWR dumps, every one a trigger the board fired live. All are 16-bit, 24
frames at 2 ms.

| Source | Real shot | Fired early (shot lost, ball still on the mat) | No strike at all | Label from |
| --- | --- | --- | --- | --- |
| Hugo, 2026-11-01 studio | 60 | 6 | 58 | the session report's categories (`captures_20261101.json`) |
| Robin, 2026-11-21 TrackMan | 17 | 6 | – | camera: ball leaves / stays on the mat |
| Robin, 2026-11-22 Toptracer | 5 | – | – | individually paired shots |
| Robin, 2026-11-25 TrackMan | 4 | 3 | – | camera |
| **Total** | **86** | **15** | **58** | |

Robin's events without a camera check or an individual pairing were left out.
Settings per run come from the kiosk logs: watched bin 36 (Hugo, tee bin 34),
42 or 48 (Robin, tee bins 40 and 46); SNR 1.5, 2.0 or 3.0 as each run had it.
Each board's calibration was applied (the reference file for Hugo's, Robin's
provisional file for his).

## Results

### 1. On real shots the trigger rule fires at the right moment

Replayed at the live settings, the rule fires again on 67 of the 86 real
shots. On 65 of those 67 it fires **one frame (2 ms) before the ball's first
tracked point**, so practically at impact. 56 fired by the club crossing the
tee's range, 11 by the "end" rule.

> **Correction (same day).** "The ball's first tracked point" is the board's
> ball tracker's, which usually follows the club
> ([ball line report](../ball-line-2026-11-30/README.md)). Found as a straight
> line instead, the ball leaves the tee within ±5 ms of the fire on Robin's
> dumps, so this holds for them. On Hugo's 2026-11-01 dumps the ball's line
> crosses the tee 13-29 ms before the replayed fire: those dumps start at or
> after impact, and the rule's timing there is not shown by this replay.

So the 27-50 ms delays seen in Robin's logs between impact and `S!` do not come
from the trigger rule. They come after it: the board's notice over UART, the
Pi, `S!`, the OPS's segment, or the OPS having fired on its own first.

### 2. The dumps cannot explain most false triggers

| | Fires again in the replay |
| --- | --- |
| Real shots | 67 of 86 |
| Fired early (ball on the mat) | 4 of 15 |
| No strike | 9 of 58 |

The board fired on all 159 live. On 60 of the 73 false triggers, the same
frames replayed do not fire, although they hold a club track (4-5 points
median). The decision rests on what happened before the dump's first frame:
about 18 ms of frames before the fire are kept. It also rests on state the dump
does not store, such as the trigger's learned noise floor and the club track's
earlier points. The same goes for 19 of the 86 real shots.

**This is the main limit, and it is a data problem, not a tuning one.** To
find out why false triggers fire, the board has to record its own reason with
each fire (see Recommendations).

### 3. Moving the watched bin past the ball loses real shots

The plan's self-trigger block 1 (`--iwr6843-self-trigger-offset-m` 0.4, then
0.6) moves the watched bin 2 and 4 bins further out than the live 0.2 m:

| Setting | Real shots that still fire (of 67) | On time (±2 ms) | False triggers that still fire (of 13) |
| --- | --- | --- | --- |
| Live (offset 0.2 m) | 67 | 65 | 13 |
| Offset 0.4 m (+2 bins) | 48 | 42 | 6 |
| Offset 0.6 m (+4 bins) | 38 | 26 | 5 |
| Watched bin on the tee (−2 bins) | 60 | 16 (fires 4-6 ms early) | 8 |

It removes about half of the replayable false triggers, but loses 19 to 29
real shots. The club never gets past the ball in range: at impact its echo
merges with the ball's 3-12 bins short of it, so the crossing rule has nothing
to cross. **Drop block 1 from the session.**

### 4. Other single settings: small trade-offs, no clear winner

| Setting | Real fired (of 67) | On time | False fired (of 13) |
| --- | --- | --- | --- |
| Live | 67 | 65 | 13 |
| SNR 2.0 for all | 66 | 62 | 9 |
| SNR 3.0 for all | 65 | 60 | 8 |
| SNR 4.0 for all | 63 | 57 | 7 |
| Club min confidence 0.4 | 66 | 63 | 9 |
| Approach bins 8 (default 12) | 54 | 47 | 6 |
| Approach bins 16 | 64 | 58 | 12 |
| Past bins 1 / 5 / 8 (default 3) | 58 / 60 / 58 | 54 / 57 / 51 | 9 / 11 / 8 |
| End rule min speed 25-35 m/s, or end rule off | 66-67 | 64-65 | 13 |
| Club standing frames 4 | 65 | 56 | 10 |

On all 159 dumps, including the ones that do not replay, the best
combinations were:

| Setting | Real fired (of 86) | On time | False fired (of 73) |
| --- | --- | --- | --- |
| Live | 67 | 65 | 13 |
| SNR 2.0 + club min confidence 0.4 | 66 | 62 | 11 (2 new) |
| SNR 3.0 + club min confidence 0.4 | 65 | 58 | 8 (1 new) |

Thirteen replayable false triggers is too few to pick settings on. A higher
SNR with a club minimum confidence of 0.4 is worth one block. Nothing here
justifies a new default.

## Limits

- **Missed shots are invisible.** A swing the board never fired on left no
  dump, so a setting cannot be checked for real shots it would newly miss
  outside these 86.
- **About 18 ms before each fire.** Settings that would fire earlier than the
  live rule cannot be judged before the first frame.
- **The replay starts cold.** Its noise floor and club track start empty at the
  dump's first frame. That is why the false triggers mostly do not reproduce.
- **Labels.** Hugo's labels come from the session report's categories, and
  Robin's from his camera review and pairings. Robin's 2026-11-21 and 22 dumps
  fall back on the tee bins of his 2026-11-25 runs (40 and 46, watched bin +2)
  and SNR 1.5, except where a run name says otherwise.

## Recommendations

1. **Session plan:** drop self-trigger block 1 (offset 0.4/0.6 m). Keep the
   offset at 0.2 m. Optionally run one block at SNR 3.0 with club minimum
   confidence 0.4.
2. **Firmware 1.0.5, a fire record.** With each fire, store the trigger's state
   in the dump header or as a CLI line the kiosk logs:
   - the noise floor
   - the club track's points (range, time, Doppler, confidence) since it was
     acquired
   - the rule that fired (`crossing`, `end`, `leave`) and the tee and band
     bins

   Then every false trigger can be replayed exactly. Today 60 of 73 cannot be.
3. **Data:** the "record loose" block in the plan (low SNR, notes in order),
   plus `triggerLog track` logged after every fire until (2) exists.
4. **Timing:** the rule fires at impact. Chase the delay after it: the board's
   notice to the Pi, `S!`, and the OPS's own speed trigger.

## Re-running

From an `openflight` checkout on `feat/iwr-self-trigger`, with the two
releases unpacked under one folder (`nov01/x/...` and `robrel_zip/x/...`):

```bash
TRIGSIM_DATA=/path/to/that/folder uv run python docs/reports/trigger-replay-2026-11-30/scripts/dataset.py
uv run python <this folder>/scripts/sweep.py      # one setting at a time, the replayable dumps
uv run python <this folder>/scripts/combos.py     # combinations, all 159 dumps
```

`sim.py` replays one dump with a given watched-bin shift, SNR, firmware
tunables and range-impact settings. The range-impact settings are not replay
tunables, so `sim.py` sets them on the C config directly. `data/` holds the
baseline and both result tables.
