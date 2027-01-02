# Next studio tests

What to run on the next studio visit and at home before it. It follows the
[2027-01-02 session](reports/studio-session-2027-01-02/README.md), which ran
**IWR firmware 1.1.0** with real shots for the first time but had **no
TrackMan**. So the next visit is about the reference: are the launch angles
right, and do the new trigger rules lose shots? Change one thing per block, and
write down TrackMan's shot number for every swing, hit or not. Updated
2027-01-02.

## What this session tests

Each row is one test with one question. "Must" rows come first on the day; if
time runs out, the rows below them wait for the next visit.

| # | Test | The question | Where | What settles it | Priority |
| --- | --- | --- | --- | --- | --- |
| H5 | The board's missing angle | Why does the board give no launch angle when the Pi finds one in the same capture? | Home, no Pi | A cause for the 21 hits of 2027-01-02 | Must |
| B | New rules against old | Does 1.1.0 fire early less often than the old rules, without losing shots? | Studio | Early, backswing and lost shots per 25, same golfer, same day | Must |
| L | Launch angle | Is the Pi's launch angle right? Is the board's, when it gives one? | Studio | Error against TrackMan on block B's shots; no extra swings | Must |
| A | Non-shots | Which movements without a ball fire the trigger, and what does the board say about them? | Studio | Fires per kind of movement, and the no-ball verdict for each | Must |
| J | OPS freezes the IWR, longer capture | Does a 72 ms capture bring back the launch angles the 48 ms one lost? | Studio | Shots with an angle out of 15 (48 ms: 6 of 26) | Should |
| S1 | Empty bay | Does 1.1.0 fire with nobody in the bay, at SNR 3 and 2? | Studio | Fires in 3 minutes at each | Should |
| C | Address routine | Is it movement at address that sets off the backswing fires? | Studio | Backswing fires after standing still against after a waggle | If B has backswing fires |
| D | SNR 2 against 3 | Which SNR gives more on-time triggers for the same golfer? | Studio | The four counts per SNR | If time |
| H4 | OPS trigger on a wire | Does the OPS's detection pin move when the OPS triggers itself? | Home | Edges in the pin log at each trigger | If time |
| F | 2.0 m | Do the 7-iron and the wedge read the same at 2.0 m as at 1.8 m? | Studio | OPS speeds and launch angle against TrackMan at both distances | If time |
| G | Driver on a tee | Why does the OPS read the driver low? | Studio | Each misread marked, with its raw OPS capture | If time |
| I | Read-back cost | How many shots does `--debug` cost? | Studio | Lost shots in 15 swings without it | If time |

Block B is what [openflight #500](https://github.com/open-flight/openflight/issues/500) asks for. All the self-trigger work is tracked in
[openflight #501](https://github.com/open-flight/openflight/issues/501).

**What 2027-01-02 showed** ([report](reports/studio-session-2027-01-02/README.md)):

- **1.1.0 works on the board.** With both triggers armed, the IWR's own trigger
  caught 21 of 26 shots on 1.1.0, against 4 of 11 on 1.0.6 before it. Every fire
  on a hit came close to the strike and none in the backswing. The shots are
  counted from the OPS's triggers, not from a reference.
- **The misses look alike.** Four of the five left the same near-miss record: a
  club track of 4 points, still `pending`.
- **The kiosk hides angles it has.** The Pi accepted a launch angle on all 21
  hits on 1.1.0. With the self-trigger on, the kiosk shows only the board's own
  angle, and the board gave none on 16 and an implausible one on 5. Every shot
  showed an estimate. That is test H5.
- **OPS freezing the IWR ([openflight #531](https://github.com/open-flight/openflight/pull/531)):** no noise fires at 50 mph and magnitude
  50, 26 confirmed hits, but the Pi got an angle on only 6. The OPS fires about
  27 ms before impact, so the 48 ms capture ends about 15 ms after it. Block J
  tries the 72 ms profile.
- **Practice swings are shots to both triggers.** The OPS fired on all 11
  recorded at 18:40-18:42, the IWR on 4. The kiosk saved all 11.
- **DSP scoring passes and no frame was lost** on either firmware version
  ([openflight #489](https://github.com/open-flight/openflight/issues/489), [openflight #428](https://github.com/open-flight/openflight/issues/428)).
- **The near-miss log works** and survives the kiosk's stop ([openflight #492](https://github.com/open-flight/openflight/issues/492)).

**Still true from 2026-12-25:**

- Start at SNR 3. SNR 1 fires on its own in this bay, on 1.0.6 and on 1.1.0.
- Shots are lost while a capture is read back (7-10 s with `--debug`). Wait
  for the kiosk to show the shot before the next swing.
- With an on-time trigger the OPS ball speed is right on irons and wedges.
  The driver reads low on 9 of 22, at 1.8 m and at 2.0 m alike.
- Still owed: most of the non-shots block, the 7-iron and wedge at 2.0 m, and
  SNR 2 against 3 with one golfer.

**Settled, so not repeated:**

- H1 DSP scoring, H2 frame time and H3 near-miss log: done on 2027-01-02.
- Block K (both triggers side by side) works and is now how block B is run. It
  is merged ([openflight #521](https://github.com/open-flight/openflight/pull/521)).
- Block E (when the OPS fires against impact): 4-40 ms before impact, median
  26, on the 29 of 51 hits where the OPS data shows the impact. Block B adds to
  it without extra swings.
- The OPS trigger needs `--trigger-threshold 50 --trigger-magnitude 50` in this
  bay. At magnitude 15 it fires on noise every 3 s; with the default 25/25 it did
  not fire at all, which is not explained.
- `--debug` on in every block (no `.l3dump` and no Pi angle without it), except
  block I.
- The tee distance is not decided, about 1.8-2.0 m ([openflight #385](https://github.com/open-flight/openflight/issues/385)).
  In this bay the unit cannot slide back, so the ball is moved instead.
- Dropped: the ball detector, follow lead and veto blocks. On 2027-01-02 the
  ball detector locked 71 to 122 times a minute with no ball there.

```mermaid
flowchart LR
  subgraph home["At home"]
    A1["H5: why the board<br/>gives no angle"] --> A2["Radar height, lamp,<br/>launcher, old rules start"] --> A3["TrackMan login<br/>tested"]
  end
  subgraph studio["Studio"]
    B0["Measure,<br/>S1 empty bay"] --> BB["B and L: new rules<br/>against old,<br/>angles against TrackMan"] --> BA["A: non-shots"]
    BA --> BJ["J: OPS freeze,<br/>72 ms capture"] --> BF["C, D, F, G, I<br/>if there is time"]
  end
  subgraph after["Afterwards"]
    C["Copy everything<br/>off the Pi"] --> P["Pair with TrackMan"] --> Q["Publish, and post<br/>the counts in #500"]
  end
  home --> studio --> after
```

## Step by step

The short version. Tick the steps off as you go; each links to the details
further down.

### Days before, at home

- [ ] **0. Software.** Pi on `feat/iwr-self-trigger`, updated. The board already
      has **1.1.0**. Put block B's flags in the launcher and start it once with
      each set of rules. [Details](#software)
- [ ] **1. H5 The board's missing angle.** Desk work on the recordings.
      [Details](#h5-the-boards-missing-angle)
- [ ] **2. TrackMan login.** Log in at home and check that the account can
      record a session. On 2027-01-02 the login failed in the bay, and the whole
      visit has no reference.
- [ ] **3. Radar height.** Measure floor → antenna centre on this unit and
      put it in the launcher. The 0.04 m there was never measured, and it moves
      every launch angle. [Details](#measure)
- [ ] **4. Light for the camera.** A lamp that can stand beside the unit and
      light the ball. [Details](#camera-light-and-picture)
- [ ] **5. Pi.** Battery charged and the charger packed (38% at the end of
      2027-01-02), old sessions copied off, at least 10 GB free, clock
      synchronised. [Details](#pi-logs-that-survive-a-reboot)
- [ ] **6. If there is time:** [H4](#h4-ops-speed-trigger-on-a-wire) and the
      [can calibration](#iwr-azimuth-re-measure-with-the-can-then-save).
- [ ] **7. Pack.** **Tape measure** (forgotten on 2027-01-02), laser, alignment
      stick, inclinometer, lamp, charger, the shot sheet, balls, tees, driver,
      7-iron and wedge.

### In the studio: set up

- [ ] **8. TrackMan first.** Log in and hit one shot that TrackMan records. If
      it cannot be made to work, skip B, L, F and G, and run A, S1 and J with the
      camera.
- [ ] **9. Place the unit** on the floor beside the TrackMan, square to
      TrackMan's target line. Ball at **1.80 m**. [Details](#placement)
- [ ] **10. Measure** tee and net from the enclosure front, the ball height
      on the mat **and** on the driver tee, and the tilt. Write down every
      raw reading. [Details](#measure)
- [ ] **11. Start** OpenFlight from the desktop icon with the measured values.
      [Details](#start-and-check)
- [ ] **12. S1 Empty bay:** 3 minutes each at SNR 3 and 2, ball on the tee,
      nobody inside. Then back to SNR 3. [Details](#s1-empty-bay)
- [ ] **13. Lamp on,** then check the camera preview: the kiosk must not
      report insufficient lighting.
- [ ] **14. One test shot:** OPS speed, IWR dump and camera clip saved, and
      TrackMan shows the shot. Note both clocks' times for it.

### In the studio: the blocks, in order

One golfer per block. Restart the kiosk between blocks, so each block has its
own session file, and **set the club again after every restart**: several shots
of 2027-01-02 are saved under the wrong club.

- [ ] **B. New rules against old, 7-iron, SNR 3, 1.80 m:** 25 shots on the new
      rules, then 25 on the old ones (restart with the two flags). Mark each shot
      on time, early, backswing or lost.
      [Details](#block-b-new-rules-against-old)
- [ ] **L. Launch angle:** nothing extra to hit. Write down TrackMan's launch
      angle for every shot of block B. [Details](#block-l-launch-angle)
- [ ] **A. Non-shots, SNR 3, no ball hit:** 10 practice swings beside a teed
      ball, 10 over it, 10 waggles at address, 5 stopped takeaways, walking past
      the unit twice. Every fire here is false. [Details](#block-a-non-shots)
- [ ] **J. OPS freezes the IWR, 72 ms capture:** the clone of openflight #531,
      15 shots with the 7-iron.
      [Details](#block-j-ops-freezes-the-iwr-longer-capture)
- [ ] **C. Address routine, 7-iron, SNR 3 (only if B had backswing fires):** 10
      shots after standing still for three seconds, then 10 with the normal
      waggle. [Details](#block-c-address-routine)
- [ ] **D. SNR 2 against 3, 7-iron, same golfer:** 20 shots at SNR 2, to set
      beside block B's 25 at SNR 3. [Details](#block-d-snr-2-against-3)
- [ ] **F. 2.0 m, 7-iron then sand wedge:** move the ball, re-tape, set
      `--iwr6843-tee-m`, 15 shots each. [Details](#block-f-20-m)
- [ ] **G. Driver on a tee:** set `--iwr6843-ball-height-m` to the teed
      ball, 15 shots. [Details](#block-g-driver-on-a-tee)
- [ ] **I. Read-back cost:** 15 shots without `--debug`.
      [Details](#block-i-read-back-cost)

All day:

- Write TrackMan's shot number on the sheet for every swing, and what it was:
  shot, air swing, waggle, or a shot OpenFlight did not show.
- Switch the club in TrackMan when you switch it in the kiosk.
- Wait until the kiosk shows the shot before the next swing (7-10 s).
- Write down who hits, and when that changes.

### Back home

- [ ] **15. Copy everything off the Pi** before powering it down: session
      logs, `iwr6843/`, `terminal_logs/`, the camera folder and the launchers.
- [ ] **16. TrackMan export** through SwingSync.
- [ ] **17. Pair and count** with `pair_trackman.py` from the
      [2026-12-25 report](reports/studio-session-2026-12-25/README.md).
      [Details](#after-the-session)
- [ ] **18. Publish** the session as a release, and post block B's counts in
      [openflight #500](https://github.com/open-flight/openflight/issues/500).

### Testing with Mathijs

Mathijs tests the IWR firmware builds on his rig; the development stays here.
Firmware 1.1.0 has now run with real shots here, so it is ready to try on a
second rig.

- **Flash 1.1.0** and run `scripts/hardware-test/test_iwr_firmware.py` once. Two
  results seen here are not faults of the board: the trigger checks fail at
  SNR 1 if the room makes the radar fire (run them again at SNR 3), and the three
  Adaptive16 profiles do not load.
- **Run it with both triggers**, the same flags as
  [block B](#block-b-new-rules-against-old). Every shot is then saved by the OPS
  even when the IWR misses it, so missed shots count themselves.
- **Three things to send back:**
  - fires in an empty room, 3 minutes each at SNR 3 and 2;
  - 20 or more shots with `--debug`, with a note of which swings were shots
    (here the IWR caught 21 of 26);
  - 10 practice swings without a ball, in their own session.
- **The sheet needs nothing about launch angle.** The kiosk shows an estimate
  for most shots for now; the Pi's own angle is in the session log.
- **Missed shots** record themselves: the kiosk writes the board's near-miss log
  to the session log after every capture and when it stops.
- **Where the code goes.** A branch off `feat/iwr-self-trigger` in
  open-flight/openflight. Quote the firmware version and git id in every
  report.

---

Everything below explains the steps above.

## Tests at home

### Software

- [ ] The Pi's checkout is on `feat/iwr-self-trigger`, updated, and its
      `ui/dist` is built from the same version. The board reports
      `[IWR6843] Firmware 1.1.0` and no "flash" warning.
- [ ] The launcher has both triggers on:

      ```
      --trigger hardware --trigger-threshold 50 --trigger-magnitude 50
      --iwr6843-self-trigger --iwr6843-self-trigger-snr 3.0 --debug
      --camera-capture-post-ms 100
      ```

- [ ] Start it once as it is and read
      `Trigger rules in force: minPoints=4 confirmFrames=3 confirmHits=2 ...` in
      the log. Start it again with `--iwr6843-club-min-points 3
      --iwr6843-leave-confirm 0` added and read `Trigger rules in force (changed
      from the firmware's by the kiosk flags): minPoints=3 confirmFrames=0 ...`.
      That second start has not been tried on this unit, and half of block B
      needs it.
- [ ] For block J: the clone of [openflight #531](https://github.com/open-flight/openflight/pull/531) (`~/openflight-pr531` on this Pi) is
      up to date and starts with the 3 ms profile.
- [ ] Optional, once they are merged: [openflight #535](https://github.com/open-flight/openflight/pull/535) (the kiosk and the laptop show
      the same tab) and [openflight #536](https://github.com/open-flight/openflight/pull/536) (`--units mph-m`). The kiosk refuses to start
      with a flag its version does not know, so add `--units` only after the
      update.

### H5: The board's missing angle

- **Question.** On 1.1.0 the Pi found a launch angle in all 21 captures of a hit.
  The board gave none on 16 of them and one it marked implausible and
  `fallback` on the other 5. Why?
- **Do.** No radar needed. The captures and both results are in the
  [2027-01-02 release](https://github.com/HuggeK/OpenFlight-Radar-Workbench/releases/tag/studio-triggers-2027-01-02);
  the table has them side by side (`pi_launch_deg`, `board_launch_deg`). For each
  hit, find the step where the board drops the angle: the ball's position, the
  ball track, or the plausibility check. The kiosk log's `Onboard result` and
  `No-ball verdict` lines say what the board had.
- **Write down.** One reason per hit.
- **Result that settles it.** One of these:
  - one common cause in the firmware: an issue with the captures that show it;
  - the board needs something the Pi does not (a locked ball, for one): then the
    choice is whether the kiosk may show the Pi's angle when `--debug` is on. That
    should wait for block L, which says whether the Pi's angle is right.
- **Look at these first.** The Pi read -2.3° and -2.0° on two 5-hybrid shots
  (18:35:53 and 18:38:07), which looks wrong, and it gave an angle to two
  practice swings (18:41:53 and 18:50:07).

### H4: OPS speed trigger on a wire

- **Question.** When the OPS triggers itself on speed, does its detection
  output (J3 pin 1) move at that moment? It moved 0.17 ms after a freeze the
  Pi commanded (2026-11-01); nobody has looked at it on the OPS's own
  trigger. A wire would save the 12 ms it takes through the Pi.
- **Do.**
  - Wire J3 pin 1 to the Pi's pin 12 (GPIO18), as on 2026-11-01, and start
    the logger: `session_tools/gpio_j3_logger.sh`.
  - Start the kiosk with the launcher of block B.
  - 10 practice swings in front of the unit, one every 10 s.
- **Write down.** The time of each swing. Keep the pin log.
- **Result that settles it.** An edge in the pin log at each OPS trigger: the
  wire works. No edges: the path needs another signal.

## Work before the session

None of this needs the studio. The dumps of 2026-12-25 and 2027-01-02 carry the
board's fire record.

| What | Data | Question |
| --- | --- | --- |
| The board's missing angle | 21 hits on 1.1.0, 2027-01-02 | Test [H5](#h5-the-boards-missing-angle) |
| Shots the IWR missed | 5 near-miss records on 1.1.0, 4 of them `range`/`pending` with 4 club points | What was the rule still waiting for, and would a looser rule also fire in the backswing ([openflight #500](https://github.com/open-flight/openflight/issues/500))? |
| Angles with the OPS freeze | 26 hits of [openflight #531](https://github.com/open-flight/openflight/pull/531), 20 without an angle | How many frames of ball flight does each capture hold? If too few, would freezing 15 ms later do the same as block J's longer profile? |
| Default OPS limits | 5 minutes of hitting without a trigger at 25/25 | Why did it not fire there, when 50/50 fired on 31 swings in 15 minutes? |
| Practice swings shown as shots | 11 practice swings with OPS data, 5 with an IWR dump | Can the kiosk tell them apart after the fact (the ball search, the camera) ([openflight #425](https://github.com/open-flight/openflight/issues/425))? |
| Backswing fires | 8 dumps of 2026-12-25 and 5 of 2027-01-02, all on 1.0.6 | Which of them still fire in the replay of the new rules, and on what? |
| Driver half-speed readings | 9 OPS captures, raw I/Q in the session logs | Where is the ball's peak in the spectrum, and what was picked instead ([openflight #393](https://github.com/open-flight/openflight/issues/393))? |
| Club speed bias | all on-time shots of 2026-12-25 | 7-iron 6 mph low, wedge 6 mph high, driver 28 mph low ([openflight #309](https://github.com/open-flight/openflight/issues/309)) |
| Pi launch angle on the 7-iron | 10 shots of 2026-12-25, 5.4° low, sd 1.8° | Does a replay with the measured radar height move it? The wedge is not low, so one height error may not explain both. |

## At home, before the session

### IWR azimuth: re-measure with the can, then save

Optional for this session: it moves horizontal launch and club path only, and
the blocks above judge the trigger and the vertical launch angle.

The azimuth zero has never been saved. It is a constant bias on every
horizontal launch and club path, about **5 yd sideways per degree on a
driver** and 3 yd on a 7-iron, and it shifts the self-trigger's swing zone
sideways (1.2 cm at the tee per 0.44°). The 2026-11-18 hallway trial
([#2](https://github.com/HuggeK/OpenFlight-Radar-Workbench/issues/2), raw data
in [release `can-azimuth-2026-11-18-trial`](https://github.com/HuggeK/OpenFlight-Radar-Workbench/releases/tag/can-azimuth-2026-11-18-trial))
found a steady offset of about **−0.21 rad of phase (≈ 4°)**, very repeatable
(each mark's five freezes within 0.04°). It was a trial and was **not saved**.

Refitting the trial with the tape's zero as a free unknown (2026-11-22) gives
−0.212 rad again, so the value holds. What is left, 1-3° on single marks, comes
from the set-up: the can on the 0 cross sat 2-4 cm off the tape's zero, the
boresight was a floor crease, the cross tape was not squared, and the bag,
stand and bin on the right hid the can beyond r245. Re-measure once with those
fixed, then save:

![Can re-measure, top view: a laser or chalk line from the antenna centre, a 3-4-5 squared tape at 1.285 m with its zero on the 0 cross, two check tapes from ±30 cm on the front face, and the right side cleared of reflectors](assets/can-remeasure.svg)

- [ ] Kiosk stopped (it owns the UART); unit on the floor without feet, taped
      down, as in the trial.
- [ ] **1** Laser or chalk line from the antenna centre (the point halfway
      between the RX row and the TX group, see #2 §1), not a floor crease.
- [ ] **2** Cross tape squared with 3-4-5 (30 cm along the line, 40 cm along
      the tape, 50 cm across), its zero pinned **on** the 0 cross.
- [ ] **3** Left/right check before `e1`: tapes from two points on the front
      face, 30 cm either side of the antenna mark, to the 0 cross. Note the
      difference; the 0 cross is off by about 2.2 × that difference.
- [ ] **4** Clear the right side of the line (bag, metal stand, bin). If it
      cannot be cleared, use `--marks "61 122 183 245"`.
- [ ] **5** Warm up: one `e1` round or ~10 min of RF before the first capture
      (b1 → b3 drifted 0.4° as the RX warmed from 54 to 62 °C).
- [ ] Capture and analyse with the session script from #2:

      ```bash
      mkdir -p ~/bench/can_az_$(date +%Y%m%d) && cd ~/bench/can_az_$(date +%Y%m%d)
      curl -fsSLO https://raw.githubusercontent.com/HuggeK/OpenFlight-Radar-Workbench/assets/issue-2-diagrams/tools/can-azimuth/run_session.sh
      bash run_session.sh --line-m 1.285      # the line distance you actually tape
      ```

- [ ] Save only when the checks from #2 pass:

      | Check | Good |
      | --- | --- |
      | Fit slope | 0.9-1.1 (the script refuses outside 0.7-1.3) |
      | Median lateral error after the fit | ≤ 2 cm (about 0.8° at 1.3 m) |
      | Offset from e1 / e2 / e3 | the same, or one grid step (0.25° of phase) apart |
      | Boresight b1 → b2 → b3 | within 0.2° |
      | Offset against the trial (−0.21 rad) | within about 0.2°; if not, find out why before saving |

      ```bash
      ~/openflight/.venv/bin/python ~/openflight/scripts/iwr6843/azimuth_check.py manifest_e2.json --save
      ```

      `--save` writes `~/.config/openflight/iwr6843_calibration.json`, keeps
      the old file as `.prev` and keeps `radar_height_m: 0.0525`.
- [ ] Verify the saved value: capture `b`, `r122` and `l122` again in a new
      folder (`run_session.sh --line-m 1.285 --marks "122" --dir ...`) and run
      `azimuth_check.py` on it **without** `--save`. Its
      `applied_azimuth_offset_rad` must be the saved value, and the fitted
      offset must agree with it within one grid step.
- [ ] **Keep `--iwr6843-azimuth-offset-deg 0`** in the launcher. The can value
      is a phase the firmware gets from the calibration file; the flag is a
      separate mount-yaw correction in degrees, added to launch and path
      afterwards. Putting the can value there counts it twice, in the wrong
      unit.
- [ ] Publish the folder (captures, manifests, reports, `session.log`) as a
      release, like the trial.

**A second check, after the session.** The IWR dumps hold the raw range data,
before any angle is worked out, so the calibration can also be applied
afterwards: replay the same studio shots with `azimuth_offset_rad` 0 and with
the can value, and compare both horizontal launches with TrackMan's. The same
shots both ways is a clean A/B, and it needs nothing extra on the day except
`--debug` (so the dumps are saved) and TrackMan's horizontal launch. What it
cannot fix afterwards is what used the calibration live: the numbers shown and
logged during the session, the board's onboard result, and the ball detector's
ball azimuth. Two limits for now:

- The replay has to produce a horizontal launch first: on the 2026-11-01 dumps
  and Robin's 2026-11-21 to 25 dumps it produced none, and Robin's live shots
  on 2026-11-25 reported no IWR horizontal launch either. Check in the first
  block that the kiosk reports an IWR horizontal launch at all.
- The can value goes to the board (`azimuth_offset_rad` in the calibration
  file). The host's horizontal estimate has its own reference,
  `--iwr6843-horizontal-phase-reference-rad`; note which one the shot's
  horizontal launch came from.

Data already on hand for the same check: 2026-11-01 (no board offset,
`config/iwr6843_calibration_reference.json`, TrackMan export in the report)
and Robin's 2026-11-25 runs (his own provisional offset, −0.196 rad, close to
the can's −0.21 rad on another board).

### Camera: light and picture

On 2026-12-25 the camera saved a clip for every trigger (91 frames at about
430 fps, no gaps), but the bay was too dark at that frame rate: the kiosk
warned at every start and withheld the camera analysis on all 67 shots.

- [ ] Bring a lamp and aim it at the ball from beside the unit. At home, start
      the kiosk with the session's camera flags and check that the log has no
      `Camera lighting is insufficient` line with the lamp on.
- [ ] Save a still and look at it:
      `curl -s http://localhost:8080/api/camera/preview.jpg -o still.jpg`.
      The ball and the tee must be visible and in focus.
- [ ] `rpicam-hello --list-cameras` lists the OV9281 with the 320×200 mode (the
      high-speed driver must be rebuilt after a kernel upgrade).

### Pi: logs that survive a reboot

- [ ] Keep the system journal on disk permanently (not only for this
      session), with a size cap so it cannot fill the card:

      ```bash
      sudo mkdir -p /var/log/journal
      sudo sed -i 's/^#\?Storage=.*/Storage=persistent/; s/^#\?SystemMaxUse=.*/SystemMaxUse=500M/' /etc/systemd/journald.conf
      sudo systemctl restart systemd-journald
      journalctl --disk-usage            # check it took
      journalctl --list-boots | tail -3  # older boots should now be kept
      ```

### Pi: room for recordings

Each trigger saves a ~0.7 MB IWR dump (with `--debug`), the OPS capture and a
camera clip (5.8 MB at 150/50 ms, ~7.3 MB at the 150/100 ms planned below);
2026-11-01 used 0.83 GB for 127 triggers. A session can reach several GB.

- [ ] See what is free and what is using it:

      ```bash
      df -h /
      du -sh ~/openflight_sessions ~/openflight_sessions/* | sort -h | tail
      ```

- [ ] Copy older sessions to the PC or a USB stick, check the copy, then
      delete them on the Pi:

      ```bash
      rsync -a --info=progress2 ~/openflight_sessions/ <pc-or-usb>:/openflight_sessions/
      ```

- [ ] Free system space: `sudo apt clean`,
      `sudo journalctl --vacuum-size=200M` (before turning on the cap above),
      and old `~/.cache/uv` builds if space is still short.
- [ ] Aim for at least ~10 GB free before the session.

### Pi: clock

Check the clock too: on 2026-12-25 the Pi and TrackMan were 7 min 26 s apart.
The pairing script works the offset out, but `timedatectl` should say the
clock is synchronised, and the test shot's time on both goes in the notes.

## Before the first shot

### Measure

![Side view: tee and net are taped from the enclosure front at antenna height; radar height is floor to antenna centre; ball height is mat plus 0.021 m](assets/issue-2/side-view.svg)

| Flag | Measure | Last value |
| --- | --- | --- |
| `--iwr6843-tee-m` | Tape from the **enclosure front** (at antenna height, not the bottom lip) → ball centre, horizontal. Enter the reading as it is; the software adds the array depth. | 1.80 and 2.00 on 2026-12-25; 1.79 on 2027-01-02, from the radar, not taped |
| `--iwr6843-net-m` | Same start point → net | 5.40 |
| `--iwr6843-radar-height-m` | Floor → antenna centre | 0.04, **not measured** |
| `--iwr6843-ball-height-m` | Same floor → ball centre. Measure it on the mat and on the driver tee. | 0.052 on the mat; the driver tee was not measured |
| `--iwr6843-tilt-deg` | Inclinometer on the IWR mount; note both readings | 10.1, inclinometer effective 9.5-9.8 |
| array depth | Nothing to pass unless it was measured; the kiosk logs the value it uses | default 27 mm |
| azimuth | Nothing to pass: the calibration file from [the can](#iwr-azimuth-re-measure-with-the-can-then-save) | never calibrated |

Measure both heights from the floor the unit stands on (lay a level across if
the mat is higher). **Write down every raw tape reading**, not only the flag
values.

### Start and check

- [ ] Start OpenFlight from the desktop icon, not over SSH (Ctrl+C must work).
- [ ] The kiosk log shows `[IWR6843] Firmware 1.1.0` and no "flash" warning,
      `[IWR6843] Calibration:` with the saved file, and the self-trigger line
      with the tee bin and SNR you set.
- [ ] The `Not measured for this setup` warning lists only what you really
      did not measure.
- [ ] The log says `Waiting for OPS hardware trigger >= 50.0 mph`.
- [ ] **Empty bay:** test [S1](#s1-empty-bay), 3 minutes at each SNR.
- [ ] At least ~10 GB free (`df -h /`).
- [ ] One test shot: OPS I/Q, IWR dump and camera clip all present, the
      session log's `trigger_offset_ms` reads about 26 (68 without
      `--trigger hardware`), and TrackMan shows the shot.
- [ ] Use `--session-location studio`, not a name that reads like TrackMan
      data.

## Placement

One position, as on 2026-12-25: the unit on the floor beside the TrackMan,
the ball inside TrackMan's hit zone. TrackMan only reports balls hit inside
its hit zone; a ball outside it is not recorded at all. The earlier L and R
positions are in the
[2026-11-01 report](reports/studio-session-2026-11-01/README.md).

- [ ] Lay an alignment stick on TrackMan's target line through the ball. Put
      the unit behind the ball, centred on the stick, pointing along it. Each
      1 cm sideways off the line biases horizontal launch by about 0.3° at
      1.8-2.0 m.
- [ ] Check that TrackMan's target is where the stick points: one test shot
      along the stick should read close to 0° horizontal launch. On
      2026-12-25 TrackMan read all 69 shots of the first golfer left of its
      target (median 3.3°), so either the golfer pulls or the stance was not
      on TrackMan's line.
- [ ] Ball **1.80 m** from the enclosure front for every block but F, **2.00 m**
      for block F. The standard distance is not decided
      ([openflight #385](https://github.com/open-flight/openflight/issues/385));
      both are being compared. Move the ball, not the unit, and re-tape after
      every move.
- [ ] Do not move the unit during a block. If it is moved or re-aimed, write
      down the time and the TrackMan shot number: on 2026-12-25 the placement
      was corrected mid-block and the shot it happened on is not known.

## S1: Empty bay

- **Question.** Does firmware 1.1.0 fire with nobody in the bay? On 1.0.6
  SNR 2 and 3 were quiet for 3 minutes. On 1.1.0 only SNR 1 has been tried, and
  it fires ([openflight #424](https://github.com/open-flight/openflight/issues/424)).
- **Do.** Ball on the tee, nobody inside, 3 minutes each at SNR 3 and SNR 2.
  Restart the kiosk for each. End on SNR 3.
- **Write down.** The start time of each run and the fires in it. Each IWR fire
  is one `[IWR6843] Capture #N complete` line in the kiosk log.
- **Result that settles it.** Zero at both: block D can use SNR 2. If SNR 3
  fires at all, raise it by 1 and write that down: every block then runs at that
  SNR.

## Block A: non-shots

- **Question.** Which movements without a ball fire the trigger on 1.1.0,
  and what does the board say about each fire? On 2027-01-02 the OPS fired on 11
  of 11 practice swings without a ball and the IWR on 4.
- **Do.** SNR 3, block B's launcher on the new rules. Say what each one is before
  doing it and leave 10 s between them, so a fire's read-back does not hide the
  next one:
  - 10 practice swings beside a teed ball;
  - 10 practice swings over the teed ball, not touching it ([openflight #499](https://github.com/open-flight/openflight/issues/499));
  - 10 waggles at address;
  - 5 stopped takeaways;
  - walking past the unit twice.
- **Write down.** On the sheet, in order: what it was, and whether the kiosk
  showed a shot, a rejected trigger or nothing.
- **Result that settles it.** Fires per kind of movement and per radar, out of
  its count. Every fire is false, and TrackMan showing nothing confirms that no
  ball left. For each IWR fire: the fire rule and the board's no-ball verdict
  ([openflight #425](https://github.com/open-flight/openflight/issues/425)).

## Block B: new rules against old

The main test of the day ([openflight #500](https://github.com/open-flight/openflight/issues/500)).

- **Question.** Does 1.1.0 fire early less often than the old rules, and does it
  lose shots doing so? On 2027-01-02 it caught 21 of 26 and the old firmware 4 of
  11, but with other golfers and clubs, and without TrackMan.
- **Do.** Both triggers on ([Software](#software)), 7-iron, ball at 1.80 m,
  SNR 3, `--debug`. The OPS then saves the shot even when the IWR misses it.
  - 25 shots on the new rules (no extra flags).
  - Restart with `--iwr6843-club-min-points 3 --iwr6843-leave-confirm 0`, check
    the log line `Trigger rules in force`, set the club again, and hit 25 more
    with the same golfer. Those run on the rules from before 1.0.7.
  - Restart without the flags afterwards.
- **Write down.** TrackMan's number for every shot, and its launch angle
  (block L). The marks below can be read from the logs and clips afterwards; note
  what you see on the kiosk:
  - **on time**: the IWR fired at the strike;
  - **early**: it fired before impact;
  - **backswing**: it fired during the takeaway;
  - **lost**: TrackMan has the shot and the IWR has no capture of it. The kiosk
    still shows the shot, from the OPS, and no camera clip is saved.
- **Result that settles it.** The four counts of the two halves side by side.

  | Count | New rules, 2027-01-02 | Old rules | In 25 shots, the old rate would give |
  | --- | --- | --- | --- |
  | Early or backswing | 0 of 21 fires on a hit | 24 of 62 shots (2026-12-25) | about 10 |
  | Lost | 5 of 26 | 13 of 51 (2026-12-25), 7 of 11 (2027-01-02) | about 6 to 16 |

  A rule of thumb for 25 shots: 3 or fewer early or backswing fires and no more
  than 6 lost says the new rules stay. 8 or more early says they do not work.
- **If the new rules lose more than the old.** Hit 10 more with only
  `--iwr6843-leave-confirm 0`, then 10 with only
  `--iwr6843-club-min-points 3`. Which one brings the shots back says which
  rule is too strict.

## Block L: launch angle

- **Question.** How far is the Pi's launch angle from TrackMan's, and is the
  board's right when it gives one? On 2026-12-25 the Pi read the 7-iron 5.4° low
  and the wedge 1.5° high.
- **Before.** The radar height measured (step 3). An error there moves every
  angle.
- **Do.** Nothing extra: use block B's shots, and the wedge in block F.
- **Write down.** TrackMan's launch angle for each shot. Do not copy the kiosk's:
  it shows an estimate on most shots.
- **Result that settles it.** From the session log, per shot: the Pi's angle
  (`measurement` in `iwr6843_capture`), the board's, and TrackMan's. The median
  error and the spread, and how many shots each gives an angle on. A steady error
  can be corrected; a spread of more than about 3° cannot.

## Block J: OPS freezes the IWR, longer capture

- **Question.** With [openflight #531](https://github.com/open-flight/openflight/pull/531) the OPS's trigger freezes the IWR through the
  Pi. On 2027-01-02 that caught the shots, but the Pi got a launch angle on only 6
  of 26 hits. Does a longer capture bring the angles back? The 48 ms capture ends
  about 15 ms after impact; the 72 ms one should end about 30 ms after it. Those
  times are worked out, not measured.
- **Do.** Start the clone's kiosk with your usual radar flags, without
  `--iwr6843-self-trigger`, and with:

  ```
  --trigger hardware --trigger-threshold 50 --trigger-magnitude 50
  --iwr6843-ops-freeze --debug --iwr6843-full-capture
  --iwr6843-config config/iwr6843_l3dump_wide_24f3ms_53bin_iq16_window_hann.cfg
  ```

  15 shots with the 7-iron. Wait for each shot to show.
- **Write down.** TrackMan's number and launch angle for each shot.
- **Result that settles it.** Shots with a launch angle out of 15, and each
  against TrackMan's. 12 or more: the mode is worth finishing. Close to the 48 ms
  rate (3 or 4 of 15): the capture's length is not the reason, and block B's mode
  is the better one.

## Block C: address routine

- **Question.** Is it movement at address that sets off the fires 0.8 s
  before impact? Eight of 62 paired shots fired there on 2026-12-25.
- **Do.** 7-iron, SNR 3, one golfer.
  - 10 shots: address the ball, stand still for a count of three, swing.
  - 10 shots: the normal routine with a waggle.
- **Write down.** Per shot, the same four marks as block B.
- **Result that settles it.** Backswing fires in each half. If the still
  half has none and the waggle half has some, the trigger needs to ignore
  what happens before the takeaway. If block B had no backswing fire at all,
  skip this block. On 2027-01-02 the new rules had none.

## Block D: SNR 2 against 3

- **Question.** Does SNR 2 give more on-time triggers than SNR 3 for the
  same golfer? On 2026-12-25 the SNR 2 block had a slower golfer and topped
  drives, so it could not be compared.
- **Do.** The golfer and club of block B, SNR 2, restart, 3 minutes of empty
  bay if S1 did not cover it, then 20 shots.
- **Write down.** Per shot, the same four marks.
- **Result that settles it.** The four counts and the share of `leave` fires
  at SNR 2, beside block B's at SNR 3. Use the better one for blocks F and G.

## Block F: 2.0 m

- **Question.** Do the 7-iron and the sand wedge read the same at 2.0 m as
  at 1.8 m? They were only hit at 1.8 m on 2026-12-25.
- **Do.** Move the ball to 2.00 m, re-tape, set `--iwr6843-tee-m 2.00`,
  restart, one minute of empty bay. 15 shots with the 7-iron, 15 with the
  sand wedge.
- **Write down.** The raw tape reading, and the four marks per shot.
- **Result that settles it.** Against 1.8 m: OPS ball and club speed error,
  the Pi launch angle (7-iron 5.4° low, wedge 1.5° high at 1.8 m), and how
  often the board finds the ball.

## Block G: driver on a tee

- **Question.** Why does the OPS read the driver low? Nine of 22 on-time
  driver shots did, five of them at half the true speed.
- **Do.** Set `--iwr6843-ball-height-m` to the measured height of the teed
  ball and restart. 15 shots, at the distance block F ended on.
- **Write down.** After each shot the kiosk's ball speed beside TrackMan's;
  mark the ones that read low and whether they read about half. Note which
  driver it is: on 2026-12-25 two were used.
- **Result that settles it.** The misreads, each with its raw OPS capture in
  the session log, to take apart afterwards
  ([openflight #393](https://github.com/open-flight/openflight/issues/393)).

## Block I: read-back cost

- **Question.** How many shots does the read-back cost? With `--debug` every
  fire is followed by 7-10 s in which the radar sees nothing.
- **Do.** Remove `--debug`, restart, 15 shots at the pace you would normally
  play.
- **Write down.** TrackMan's number per shot and whether the kiosk showed
  it. No `.l3dump` is saved in this block.
- **Result that settles it.** Lost shots out of 15, beside block B's lost
  count with `--debug`.

## Camera: record every trigger for offline tests

With `--iwr6843` the camera freezes on the IWR's trigger (not on GPIO17), and
it saves a clip for **every** trigger the IWR accepts, real or not. With both
triggers on, a shot only the OPS caught has no clip. A clip that
matches no shot is logged as unmatched but stays on disk. Those clips are the
only record of what really happened at each trigger, so they can serve as
ground truth for checking and tuning the parameters afterwards.

```mermaid
flowchart LR
  T["IWR trigger"] --> CL["camera clip<br/>150 ms before, 100 ms after"]
  CL --> CP["copy the camera folder<br/>off the Pi"]
  CP --> LB["label each clip:<br/>shot, false, early, unclear<br/>+ impact frame"]
  LB --> U1["exact false and missed<br/>counts per block"]
  LB --> U2["impact to trigger latency<br/>per shot"]
  LB --> U3["score the replays:<br/>net, LCMF, veto"]
  REF["reference still<br/>per position"] --> U4["ball position and aim:<br/>tee-m, stick, TrackMan"]
```

| Question | What to read in the clip | What it checks or tunes | Tool |
| --- | --- | --- | --- |
| Real shot, false trigger or early trigger? | Ball gone after the trigger frame, or still on the mat; club through the ball or not | The on-time, early, backswing and false counts per block | [`camera_strip.py`](../session_tools/camera_strip.py) |
| When was impact? | First frame where the ball has moved; 450 fps is 2.2 ms per frame | How early each early trigger was, beside the OPS and TrackMan figures | Per-frame `host_timestamp_ns` against `trigger_host_timestamp_ns` in `frames.npz`; by eye in the strip for now |
| Did the ball sit where the flags say? | Ball position in the frame at address, shot to shot | `--iwr6843-tee-m`, the ball detector's `range_m` and `move_cm` | Reference stills (below) |
| Which way did it start? | Ball direction in the first frames after impact, against the stick in the reference still | Aim error (camera, IWR and TrackMan all shifted) vs IWR reflections at L (only the IWR off) | `--camera-shot-analysis` (experimental) |

What the clips cannot do: a missed trigger leaves no clip (count those in the
notes), and the firmware's trigger settings (SNR, offset, bin, ball SNR)
cannot be re-run offline, because the IWR only dumps when it fires. The clips
make the counts exact and score the host-side replays (`iwr_net_replay.py`,
`lcmf_height_replay.py`); each firmware setting still needs its own block.
Do not calibrate the radar's azimuth against the camera (#2): that only lines
the radar up with the camera, and misses an error both share against the
target line. The camera can show when the two disagree.

- [ ] Picture checked at home ([Camera: light and picture](#camera-light-and-picture)).
- [ ] Camera flags in the launcher: `--camera-capture`, 320×200 at 450 fps,
      `--camera-capture-pre-ms 150` and **`--camera-capture-post-ms 100`**
      (was 50). On 2026-11-01 a real 122 mph shot looked like a false trigger
      because the trigger came 60-70 ms early and the 50 ms ended before the
      club arrived. ~7.3 MB per clip instead of 5.8 MB; 150 triggers ≈ 1.1 GB.
- [ ] Camera inputs measured:

      | Flag | Measure |
      | --- | --- |
      | `--camera-capture-mount-height-m` | Floor → lens centre (default 0.20955) |
      | `--camera-capture-lateral-offset-m` | Lens centre sideways from the IWR antenna centre, + = target-right |
      | *(no flag)* | Lens in front of the IWR antenna face (the model assumes the same plane) |
      | `--camera-capture-roll-deg` | Only if the strip is visibly tilted |
      | *(UI)* | Sensor strip `vertical_offset_px` after putting the ball on the + |
      | *(lens)* | Focus locked; a camera calibration is valid for one focus only |

- [ ] Reference still after the set-up checklist, with the
      alignment stick on the target line, the ball on the tee and nobody in
      view:

      ```bash
      curl -s http://localhost:8080/api/camera/preview.jpg \
        -o ~/openflight_sessions/studio/ref_$(date +%H%M%S).jpg
      ```

      The still comes from the preview stream. Check once that it shows the
      same view as a clip's `trigger.pgm`.
- [ ] Note the club for every block (the clip shows the strike, not the club).

## OPS sampling check

On 2026-11-01 the OPS dropped from 30 to about 20 kS/s mid-session and read
1.49 × TrackMan until a restart. It did not happen on 2026-12-25, and the
check is free:

- [ ] Every `rolling_buffer_capture` in the session log carries the OPS's
      `trigger_offset_ms`. At S#16 it is 68 at 30 kS/s and 102 at 20 kS/s. With
      `--trigger hardware` (S#6) it is 26 at 30 kS/s.
- [ ] If the kiosk's ball speeds jump to about 1.5 × TrackMan's, stop, save
      the logs and restart before going on.

## After the session

- [ ] Copy everything off the Pi before deleting anything or powering down:
      session logs, `iwr6843/`, `terminal_logs/`, the camera folder, the
      launcher and its backups, the calibration file.
- [ ] Pair with TrackMan:

      ```bash
      python pair_trackman.py <session folder> <swingsync csv> <output folder>
      ```

      The script is in the
      [2026-12-25 report](reports/studio-session-2026-12-25/README.md). It
      finds the clock offset, pairs by time and writes one row per trigger or
      TrackMan shot. Set its date in the output names first.
- [ ] Per block, with denominators: triggers on time, early, in the backswing;
      TrackMan shots with a rejected trigger or none; OPS ball and club speed
      error; Pi launch angle error; how often the board found the ball.
      `trigger_early_ms` and `ops_impact_after_trigger_ms` in the paired table
      are the two independent measures of an early fire.
- [ ] Block A: every fire with what the sheet says moved, and the board's
      no-ball verdict for it.
- [ ] Block B: the four counts of both halves, posted in [openflight #500](https://github.com/open-flight/openflight/issues/500)
      with the firmware's version and git id.
- [ ] Block L: the Pi's and the board's launch angle against TrackMan's, per club.
- [ ] Block J: shots with an angle out of 15, posted in [openflight #531](https://github.com/open-flight/openflight/pull/531).
- [ ] `list_triggers.py` from the
      [2027-01-02 report](reports/studio-session-2027-01-02/README.md) writes one
      row per trigger with the Pi's angle, the board's angle and the near miss.
      Set its session list first.
- [ ] Block G: the OPS spectrum of each misread driver shot.
- [ ] Camera: if the lamp was enough, label the clips of the early and
      backswing fires (what the club was doing at the trigger frame).
- [ ] **Setup notes** in the release README, as every shared capture needs:
      openflight commit and IWR firmware, cfg, OPS firmware, trigger flags,
      calibration file, tee, net, array depth, radar and ball height, tilt,
      who hit which block, and the TrackMan export. State the licence the
      data is shared under.
- [ ] Before publishing: strip the location data from the photos, cover the
      TrackMan login code on the screen, and leave out anything with a person
      in it unless they agreed.
- [ ] Publish the session as a release, with the `.l3dump` files.
