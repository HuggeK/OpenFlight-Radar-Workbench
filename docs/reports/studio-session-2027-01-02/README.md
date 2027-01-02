# Studio session, 2027-01-02: OPS and IWR triggers, firmware 1.0.6 and 1.1.0

Recorded by HuggeK in an indoor studio bay with a 5-hybrid and irons: the
OPS243-A's own speed trigger against the IWR6843's self-trigger, before and
after flashing IWR firmware 1.1.0. **There is no TrackMan data**: speeds,
angles and carry have no reference in this set. What each trigger was is read
from the camera clips.

## Files

The raw data (session logs, 96 `.l3dump` captures, kiosk logs, launchers, bench
outputs) is in the release
[`studio-triggers-2027-01-02`](https://github.com/HuggeK/OpenFlight-Radar-Workbench/releases/tag/studio-triggers-2027-01-02).
Here:

| Path | What |
|---|---|
| [`data/triggers_2027-01-02.csv`](data/triggers_2027-01-02.csv) | One row per trigger: what its clip shows, the speeds, and the Pi's and the board's launch angle |
| [`data/clip_labels.csv`](data/clip_labels.csv) | The hand labels of the clips |
| [`data/summary_2027-01-02.txt`](data/summary_2027-01-02.txt) | Counts per block |
| [`list_triggers.py`](list_triggers.py) | Script that made the table and the summary (standard library only) |

The camera clips are not published: people are visible in them.

## Setup

- Raspberry Pi 5. IWR config `iwr6843_l3dump_wide_24f2ms_53bin_iq16_window_hann.cfg`,
  `--debug`, self-trigger SNR 3.0.
- IWR6843 firmware 1.0.6 (`fee8a499b552`) until 18:26, then 1.1.0
  (`595791d5da4e`). OPS243-A firmware 1.3.3.
- Ball 1.79 m from the enclosure front, measured with the radar (no tape).
  Net 5.40 m, measured on 2026-12-25 and not repeated.
- Radar height (0.04 m in the launcher) and azimuth were not measured.
- Two golfers. The second one hit the 7-irons from 18:44; who hit which shot before
  that was not written down.

## Blocks

| Session | Firmware | openflight | Mode |
|---|---|---|---|
| `171317` | 1.0.6 | `feat/iwr-self-trigger` @ `9625a660` | Normal: the IWR's self-trigger freezes the OPS |
| `173927` | 1.0.6 | [openflight #531](https://github.com/open-flight/openflight/pull/531) @ `800489ef` | The OPS's trigger freezes the IWR, default limits (25 mph, magnitude 25) |
| `174536` | 1.0.6 | [openflight #531](https://github.com/open-flight/openflight/pull/531) | The same, magnitude 15 |
| `174645` | 1.0.6 | [openflight #531](https://github.com/open-flight/openflight/pull/531) | The same, 50 mph and magnitude 50 |
| `181448` | 1.0.6 | [openflight #535](https://github.com/open-flight/openflight/pull/535) @ `2b9d990f` | Both: `--trigger hardware --iwr6843-self-trigger` |
| `183101` | 1.1.0 | [openflight #535](https://github.com/open-flight/openflight/pull/535) | Both, same flags |

[openflight #535](https://github.com/open-flight/openflight/pull/535) only changes the kiosk's screens, so its trigger code is the branch's.

## Findings

"Hit" means the camera clip shows the ball being struck. In the "both" mode
only the IWR starts the camera, so a shot the IWR missed has no clip; those are
counted as shots from their speeds and from what was being hit at the time. Shots
are counted from the OPS's triggers, so a hit that both radars missed does not
show anywhere.

1. **With both triggers armed, the IWR's own trigger caught 4 of 11 shots on
   1.0.6 and 21 of 26 on 1.1.0.** Same bay, ball spot and settings,
   but not the same golfers and clubs throughout. Not counted: 18:49:56
   (57 mph, no clip), which may be a practice swing.
2. **Every fire of 1.1.0 with a hit in its clip came close to the strike**,
   read by eye from the clips: the latest about 16 ms after it. No backswing fire was seen on 1.1.0. On 1.0.6
   in normal mode 5 of 27 fires were in the backswing, and 3 of the 10 hits
   were fired on 30-40 ms early.
3. **The misses on 1.1.0 look alike.** In 4 of the 5 missed shots
   the near-miss log's newest record is a club track with 4 points whose verdict
   was still `pending`. Its age (2.3-2.6 s) fits the time the OPS takes to read
   out, so it is most likely the shot itself.
4. **OPS trigger freezing the IWR ([openflight #531](https://github.com/open-flight/openflight/pull/531)), limits 50/50:** 31 shots saved,
   26 of them hits, 4 practice swings and 1 without a clip. One more trigger
   was lost to `parse_failed`. No fires on noise. With the default limits it
   did not fire in 5 minutes of hitting (not explained), and with magnitude 15 it fired
   on noise about every 3 s.
   The Pi got a launch angle on only 6 of the 26 hits. A likely reason: where the
   OPS data shows the impact (14 hits), it came 27 ms after the OPS's trigger
   (median, 6-37 ms), and the Pi froze the IWR 12 ms after that trigger. By the
   kiosk's own estimate the capture then ends about 15 ms after impact.
5. **Neither trigger tells a practice swing from a shot.** The OPS fired on 11
   practice swings at 18:40-18:42 and the IWR on 1.1.0 on 4 of those. The kiosk
   saved all 11 as shots. Seven have no clip; the golfer said they were practice
   swings.
6. **The Pi worked out a launch angle on all 21 hits on 1.1.0, and the kiosk
   showed none of them.** With the self-trigger on, the kiosk shows only the
   board's own angle; the Pi's goes to the log. The board gave no angle on 16 of
   the 21 hits and one it marked implausible on the other 5, so the kiosk showed
   an estimate every time. Both are in the table (`pi_launch_deg`,
   `board_launch_deg`).
   - The Pi's angles run from -2.3° to 30.1°. Nothing here can check them, and
     the two at -2° look wrong.
   - In normal mode on 1.0.6 the Pi got an angle on 7 of 10 hits. The 3 without
     are the 3 that were fired on early.
   - The Pi also gave an angle to practice swings: 2 of 5 on 1.1.0 and 2 of 4 in
     the [openflight #531](https://github.com/open-flight/openflight/pull/531) block.
7. **DSP scoring passes on both versions** (`iwr6843_dsp_probe.py
   --acceptance`, exit 0). In the kiosk on 1.1.0: 570,583 frames scored,
   27 fires, no failure, no fallback, no dropped frame. On 1.1.0 the probe's
   own two minutes had no fire.
8. **No frame was lost in the frame-time runs.**

   | Fires / frames over 2 ms, 60 s each | Detector off | On | Following |
   |---|---|---|---|
   | 1.0.6 | 3 / 0 | 4 / 3 | 11 / 6 |
   | 1.1.0 | 0 / 0 | 0 / 1 | 0 / 0 |

   In the kiosk on 1.1.0, detector off, 20 of 567,386 frames ran over (23 ms at
   most), so the ball detector is not the only cause. The script's per-stage
   times are not per run: `triggerLog perf` keeps counting from power-on.
9. **The ball detector locks without a ball:** 71 and 103 times in 60 s on
   1.0.6, 122 and 116 on 1.1.0, on an empty mat with a club moving.
10. **The near-miss log survives the kiosk's stop** (`held=3`).
11. **Board test suite on 1.1.0:** the trigger checks fail at SNR 1 (it fires
    on an empty lane here) and pass at SNR 3. The three Adaptive16 profiles do
    not load. The ball and swing checks were not run.

## Wrong club names in the logs

- 17:47:00-17:49:52 are saved as driver. The clips show no driver: the first four
  look like the 5-hybrid, the rest an iron.
- 18:22:25 and 18:44:20 are saved as 5-hybrid and 18:31:26 as driver; the clips
  show an iron.

## Re-running the analysis

```bash
python list_triggers.py <release folder>/2027-01-02 data/clip_labels.csv data
```
