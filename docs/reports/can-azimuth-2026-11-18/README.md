# Can azimuth calibration: hallway trial, 2026-11-18

Moved from [issue #2](https://github.com/HuggeK/OpenFlight-Radar-Workbench/issues/2) on 2026-12-01, unchanged. The method and the next re-measure are in [NEXT_STUDIO_TESTS.md](../../NEXT_STUDIO_TESTS.md#iwr-azimuth-re-measure-with-the-can-then-save).

**Raw data, photos and report: [release `can-azimuth-2026-11-18-trial`](https://github.com/HuggeK/OpenFlight-Radar-Workbench/releases/tag/can-azimuth-2026-11-18-trial)** (113 captures, manifests, reports, summaries).

<img src="https://raw.githubusercontent.com/HuggeK/OpenFlight-Radar-Workbench/8e64382277ea90b8a68e9a33d5eb650adaed0d86/docs/assets/issue-2/session-2026-11-18/IMG_2880.jpg" width="640" alt="The can on the tape line, with the OpenFlight in the background">

| | |
| --- | --- |
| <img src="https://raw.githubusercontent.com/HuggeK/OpenFlight-Radar-Workbench/8e64382277ea90b8a68e9a33d5eb650adaed0d86/docs/assets/issue-2/session-2026-11-18/IMG_2883.jpg" width="320" alt="The set-up from above: unit, tape measure and tape line"> | <img src="https://raw.githubusercontent.com/HuggeK/OpenFlight-Radar-Workbench/8e64382277ea90b8a68e9a33d5eb650adaed0d86/docs/assets/issue-2/session-2026-11-18/IMG_2879.jpg" width="200" alt="The can in front of the radar"> |
| <img src="https://raw.githubusercontent.com/HuggeK/OpenFlight-Radar-Workbench/8e64382277ea90b8a68e9a33d5eb650adaed0d86/docs/assets/issue-2/session-2026-11-18/IMG_2886.jpg" width="320" alt="Tape measure along the masking-tape line"> | <img src="https://raw.githubusercontent.com/HuggeK/OpenFlight-Radar-Workbench/8e64382277ea90b8a68e9a33d5eb650adaed0d86/docs/assets/issue-2/session-2026-11-18/IMG_2888.jpg" width="200" alt="Pencil marks on the masking-tape line"> |


| Set-up | Value |
| --- | --- |
| Firmware | 1.0.4 (`eb8e34cfa20c` build, same firmware source as #368) |
| Unit | On the floor, no feet; antenna centre 52.5 mm up (`radar_height_m: 0.0525`) |
| Enclosure front → door | 268 cm |
| Enclosure front → tape line (can axis) | **128.5 cm**, so `--line-m 1.285` |
| Room at the line | Narrow side: wall about 74.5 cm from the centreline (50 cm beyond the 245 mm mark); the other side has more. Marks kept symmetric to ±20°, set by the narrow side |
| Cross tape | Bowed about 1.2 cm toward the radar: ends at ±50 cm measure ~137.8 cm from the front. Effect ≤ 0.02° at the outer marks, same sign both sides, so slope only |
| Marks | 0, ±61, ±122, ±183, ±245, ±308, ±372, ±438, ±506 mm (taped from a plan for a 1.39 m line, so at 128.5 cm they sit at ±2.7° to ±21.5°; 1 cm of tape = 0.45°). ±15° to ±20° are marginal (can edge 34 to 21 cm from the wall, wall echo 17 to 11 cm behind the can); ±22.5° would be 14 cm from it and is left out. Folders `r61`/`l61` … `r506`/`l506` |
| Capture order | `e1 b1 r61 l61 r122 l122 r183 l183 r245 l245 e2 b2 r308 l308 r372 l372 r438 l438 r506 l506 b3 e3` |
| Why so wide | ±20° halves the slope's uncertainty compared with ±10° (±15° alone cuts it by a third) and shows whether the error grows with angle. If a marginal mark stands out in the summary, delete its folder and rebuild the manifests |
| Can | Aluminium, 57 mm across, 145 mm tall, standing on the floor (`--height-m 0.0525`) |
| Room temperature | 22.6 °C |
| Chip temperature | Hottest RX channel 54 °C at b1, rising to 61–62 °C at b2 and b3 |
| Captures | 109 kept of 113. Set aside in `_excluded/`: the second `e2` run (stopped after 3 freezes) and `b1`'s 5th freeze (16 frames, short) |
| OpenFlight camera picture | Black frame, at auto and at a fixed 200 ms exposure. Check for a lens cover or a camera fault before the next session |
| Raw data | Copied off the Pi (113 `.l3dump`, manifests, reports, summaries; archive sha256 `b0806179…`), for release in this repo |

**Reference line: a floor crease, not a laser.** Boresight was taken along a crease between floorboards, because no laser or chalk line was at hand. The crease is straight, but nothing guarantees that it is square to the enclosure front, or that it passes exactly through the antenna centre. Either error rotates the 0° line, and the fit reports that rotation as part of the azimuth offset. Averaging does not remove it.

Each 10 mm the crease is off at the can is 0.44°: 2.2 yd on a driver and 1.2 cm of swing-zone shift at the tee (see the error budget above).

How to bound it without a laser: from two points on the front face, 30 cm either side of the antenna mark, the tapes to the 0 mark should read the same. The 0 mark's sideways error is about **2.2 × the difference** between the two readings: 3 mm apart means about 7 mm off, or 0.3°. Record that difference here. Until the offset is repeated with a chalk line or laser, treat the result as good to about ± that number.

**Cross tape: laid down by hand, not squared, to be re-measured.** The tape measure across boresight was put down without a 3-4-5 check, so it may sit at an angle to boresight or bow slightly.

A tape up to 5° off square adds about 0.15° to the offset (0.4 cm in the swing zone); a bow is negligible. A tape zero that is off the 0 mark, or slid, adds 0.44° per cm, all of it in the offset.

The angled tape errs in the same direction on both sides (right marks read a smaller angle, left marks a larger one), so part of it lands in the offset, not only in the slope.

**Combined for this trial: about ±0.5°, which is 2.5 yd on a driver and 1.4 cm of swing-zone shift.** A re-measure with a chalk line or laser and a squared tape brings that to about ±0.1° (0.3 cm).

**Status: trial run.** Analyse it, but don't run `--save` from this session. Re-measure another day: chalk line or laser for boresight, a 3-4-5 squared cross tape with its zero pinned on the 0 mark, and the left/right tape check. Compare that offset with this one; if they agree within about 0.2°, the hallway method holds.

| Result | All 19 positions | Without r372/r438/r506 | Only ±12.5° |
| --- | --- | --- | --- |
| Offset (phase), e1 / e2 / e3 | −0.214 / −0.214 / −0.218 rad | −0.236 rad | −0.292 rad |
| ≈ azimuth (phase / π on the λ/2 baseline) | ≈ 3.9° | ≈ 4.3° | ≈ 5.3° |
| Slope | 0.956 | 1.103 | 1.078 |
| Median lateral error | 4.3–4.5 cm | 3.6 cm | 2.3 cm |
| Spread within a mark | ≤ 0.04° | | |
| b1 → b2 → b3 | −0.29° → −0.01° → +0.13° (with all positions) | | |
| Tape check, left vs right to the 0 mark | not taken | | |
| Saved with `--save` | **No**: trial run | | |

**Findings**

- **The zero is off by about 4–5°, and this is very repeatable.** All three empty captures give the same offset within one grid step, and each mark's five freezes agree within 0.04°. Uncorrected, 4° is about 20 yd sideways on a driver and about 11 cm of swing-zone shift at the tee.
- **The exact value is not settled yet.** The offset moves from 3.9° to 5.3°, and the slope from 0.96 to 1.10, depending on which marks are fitted. The residuals are structured, not random.
- **Beyond about 13° on the right, the radar is not seeing the can.** `r372`, `r438` and `r506` read 12–17° where 16–21° was taped, and `r438` reads the same as `r245`. Something on that side, or the wall, is the stronger return there.
- **The boresight captures don't match their neighbours.** In the ±12.5° fit, b1–b3 read −1.3° to −1.7°, while the ±61 mm marks either side are close to right. The can on the 0 cross was not where the tape's zero is, which fits the floor crease and the unsquared tape.
- **Boresight drifted 0.4° while the RX chips warmed 54 → 62 °C.** That is about 0.05° per °C, if the drift is thermal. Worth repeating with the unit warmed up before `e1`.
- **The photos point at two causes.** From above (IMG_2883), the unit looks turned relative to the tape line. A line about 15° off square would by itself put about −2.6° on `r506` and −1.4° on `l506`, in the measured direction. At one end of the line (IMG_2882, IMG_2888) there is a bag, a dark metal stand and a bin: strong reflectors near the marks where the radar stopped seeing the can.
- **Height reads lower the further out the can is** (to −7 cm at ±0.5 m). Heights are not trusted with a can on a hard floor, but the trend is worth a look in the dump viewer.

**Next session**

1. Chalk line or laser for boresight; a 3-4-5 squared tape with its zero **on** the 0 cross; the left/right tape check before `e1`.
2. The automatic capture script ([`tools/can-azimuth/run_session.sh`](https://github.com/HuggeK/OpenFlight-Radar-Workbench/blob/assets/issue-2-diagrams/tools/can-azimuth/run_session.sh)): it only asks when the can has to move, waits out the warm-up, checks every capture, redoes short ones, and runs the analysis at the end.

```bash
mkdir -p ~/bench/can_az_$(date +%Y%m%d) && cd ~/bench/can_az_$(date +%Y%m%d)
curl -fsSLO https://raw.githubusercontent.com/HuggeK/OpenFlight-Radar-Workbench/assets/issue-2-diagrams/tools/can-azimuth/run_session.sh
bash run_session.sh --line-m 1.285          # the line distance you actually tape
```

3. Let the radar warm up (one `e1` round, or ten minutes on) before the first capture, and keep the marks inside ±12.5° on the right until the cause of the right-side returns is found.
