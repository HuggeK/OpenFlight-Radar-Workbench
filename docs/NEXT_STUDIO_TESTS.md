# Next studio tests

What to run on the next studio visit and on the bench before it. The session
is the first on the trigger rules of **IWR firmware 1.0.7**, which have only
been replayed on a computer. Flash **1.1.0**: it fires by the same rules and
adds two kiosk flags that set them back to the rules before, without a flash
([openflight #491](https://github.com/open-flight/openflight/issues/491)). It follows the
[2026-12-25 session](reports/studio-session-2026-12-25/README.md) (81 TrackMan
shots on firmware 1.0.6). Change one thing per block, and write down
TrackMan's shot number for every swing, hit or not. Updated 2026-12-29.

## What this session tests

Each row is one test with one question. "Must" rows come first on the day; if
time runs out, the rows below them wait for the next visit.

| # | Test | The question | Where | What settles it | Priority |
| --- | --- | --- | --- | --- | --- |
| H1 | DSP scoring | Does the board score the trigger's bins on its DSP core without errors? | Home | `iwr6843_dsp_probe.py --acceptance` passes every check | Must |
| H2 | Frame time | How much of a 2 ms frame does the trigger's work take, with the ball detector off, on and following? | Home | The table from `iwr6843_frame_budget.py`; late or dropped frames in any mode | Must |
| H3 | Near-miss log | Is a swing that did not fire recorded, and does the kiosk write it to the session log when it stops? | Home | An `iwr6843_near_miss` entry for the swing in the session log, or a record in `triggerLog nearmiss` | Must |
| H4 | OPS speed trigger on a wire | Does the OPS's detection pin move when the OPS triggers itself? Does a practice swing fire it? | Home | Edges in the pin log at each trigger; fires counted on 10 practice swings | Should |
| S1 | Empty bay | How often does 1.0.7 fire with nobody in the bay, at SNR 3, 2 and 1? | Studio | Fires per minute at each SNR (1.0.6: 0, 0 and about 5) | Must |
| A | Non-shots | Which movements without a ball fire the trigger, and what does the board say about them? | Studio | Fires per kind of movement, and the no-ball verdict for each | Must |
| B | 1.0.7 against 1.0.6 | Does 1.0.7 fire early less often, without losing shots? | Studio | Early and backswing fires against 24 of 62; lost shots against 13 of 51 | Must |
| C | Address routine | Is it movement at address that sets off the backswing fires? | Studio | Backswing fires after standing still against after a waggle | Should |
| D | SNR 2 against 3 | Which SNR gives more on-time triggers for the same golfer? | Studio | The four counts per SNR | Should |
| E | OPS speed trigger with shots | When does the OPS's own trigger fire against impact, and how much does that vary? | Studio | `impact_offset_from_trigger_ms` per shot; fires on practice swings | Should |
| J | OPS trigger freezes the IWR | Does the IWR's capture hold the shot when the OPS's trigger freezes it through the Pi, and is the launch angle right? | Studio | Per shot: `OPS trigger -> IWR freeze` and `impact in the IWR's ring`; launch angle against TrackMan | If time |
| K | Both triggers side by side | How many shots get a launch angle when each radar triggers itself? | Studio | Shots with and without a launch angle; the spread of `OPS trigger -> IWR fire`; practice swings shown as shots | If time |
| F | 2.0 m | Do the 7-iron and the wedge read the same at 2.0 m as at 1.8 m? | Studio | OPS speeds and launch angle against TrackMan at both distances | If time |
| G | Driver on a tee | Why does the OPS read the driver low? | Studio | Each misread marked, with its raw OPS capture | If time |
| I | Read-back cost | How many shots does `--debug` cost? | Studio | Lost shots in 15 swings without it | If time |

Tests H1 to H3 and block B are what
[openflight #500](https://github.com/open-flight/openflight/issues/500) asks
for before more is built on 1.0.7. All the self-trigger work is tracked in
[openflight #501](https://github.com/open-flight/openflight/issues/501).

**What changed since 2026-12-25 (updated 2027-01-02):**

- **Firmware 1.0.7 exists and has not run on a board.** The range rules wait
  for a fourth club point, and the `leave` rule fires only when the ball is
  seen again in 2 of the next 3 frames. Replayed on the 2026-12-25 captures,
  fires without a known ball drop from 35 to 15 of 70, and fires with a ball
  from 35 to 31 of 38. Over all nine shared sets: 129 to 46 of 371, and 292
  to 257 of 344. The second pair is an upper bound on lost shots, which is
  why block B counts them against TrackMan.
- **Firmware 1.1.0 has a way back without a flash.** Its rules are 1.0.7's.
  Restarting the kiosk with `--iwr6843-club-min-points 3` and
  `--iwr6843-leave-confirm 0` gives the rules before 1.0.7, and a restart
  without them puts the new rules back ([openflight #491](https://github.com/open-flight/openflight/issues/491)). Block B uses this to
  hit the same 25 shots on both sets of rules on one day. 1.1.0 is merged
  into `feat/iwr-self-trigger`
  ([openflight #506](https://github.com/open-flight/openflight/pull/506))
  and has not run on a board: bring the 1.0.6 image in case it does not
  start.
- **A missed swing now leaves a trace.** The board keeps what its rules came
  closest to on the last three swings it did not fire on. On the firmware
  branch the kiosk does not fetch it on this build, so it is read by hand
  with the kiosk stopped. With
  [openflight #507](https://github.com/open-flight/openflight/pull/507)
  on the Pi (merged, not on a board yet) the kiosk reads it after every
  capture and when it stops, and writes it to the session log. Test H3
  covers both.
- **The per-shot feedback asked for in the last plan is built.** The debug
  panel shows, for the last shot, impact against the trigger, the fire rule,
  whether the IWR saw the ball and the board's verdict. Watch it during
  block B: an early fire shows on the shot it happens on.
- **A new path is worth a bench check:** the OPS triggering itself by speed
  and freezing the IWR through a wire
  ([openflight #494](https://github.com/open-flight/openflight/issues/494)).
  Two things are not known: whether the OPS's pin moves on its own trigger,
  and when that trigger fires against impact. The OPS reads speed only, so a
  practice swing should fire it too. Tests H4 and E measure all three.
- **Two experimental kiosk modes use the OPS's own trigger (2027-01-02).**
  Both are draft pull requests, so the Pi needs each one's branch in its
  own clone. Neither has run on a board.
  - [openflight #531](https://github.com/open-flight/openflight/pull/531),
    `--iwr6843-ops-freeze`: the OPS's trigger freezes the IWR through the
    Pi, without a wire and without the IWR's own rules. The launch angle
    comes from the Pi's own reading of the capture, and the OPS keeps less
    of the ball. Block J.
  - [openflight #521](https://github.com/open-flight/openflight/pull/521),
    `--trigger hardware --iwr6843-self-trigger`: each radar triggers
    itself and the kiosk pairs the two captures by time. A shot the IWR's
    rules miss still shows, with speeds and no launch angle. Block K.
- **Frame time is still not measured**
  ([openflight #428](https://github.com/open-flight/openflight/issues/428)).
  The script for it is merged; test H2 is its first run.

**Still true from 2026-12-25:**

- Self-trigger SNR 1 fired on its own in the bay (14 times in 3 minutes) and
  SNR 2 and 3 were quiet, on firmware 1.0.6. Start at SNR 3.
- Shots are lost while a capture is read back (7-10 s with `--debug`). Wait
  for the kiosk to show the shot before the next swing.
- With an on-time trigger the OPS ball speed is right on irons and wedges.
  The driver reads low on 9 of 22, at 1.8 m and at 2.0 m alike.
- The camera was too dark to analyse a shot. Bring light.
- Still owed: the non-shots block, the 7-iron and wedge at 2.0 m, and SNR 2
  against 3 with one golfer.

**Settled, so not repeated:**

- The OPS buffer split stays at S#16 for the sound and self-trigger paths.
  It holds 34 ms spare because the freeze time is not known; that is looked
  at again only once the trigger's timing is proven.
- `--debug` on in every block (no `.l3dump` without it), except block I.
- The tee distance is not decided, about 1.8-2.0 m
  ([openflight #385](https://github.com/open-flight/openflight/issues/385)).
  In this bay the unit cannot slide back, so the ball is moved instead.
- Dropped: the ball detector, follow lead and veto blocks. The ball detector
  did not find the ball on 2026-12-25, and the no-ball verdict called 27 of
  62 real shots "no ball".

```mermaid
flowchart LR
  subgraph home["At home"]
    A0["Flash 1.1.0,<br/>run its test suite"] --> A1["H1 DSP scoring<br/>H2 frame time<br/>H3 near-miss log"] --> A2["H4 OPS pin<br/>and practice swings"] --> A3["Radar height, can,<br/>lamp, disk, clock"]
  end
  subgraph studio["Studio"]
    B0["Measure, SNR 3,<br/>S1 empty bay"] --> BA["A: non-shots"] --> BB["B: 1.0.7<br/>against 1.0.6"]
    BB --> BC["C: address routine"] --> BD["D: SNR 2 against 3"] --> BE["E: OPS speed trigger"]
    BE --> BF["F, G, I<br/>if there is time"]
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

- [ ] **0. Software.** Pi on `feat/iwr-self-trigger`, updated. Flash IWR
      firmware **1.1.0** (534,212 bytes). The kiosk log shows
      `[IWR6843] Firmware 1.1.0`, no "flash" warning, and a line
      `Trigger rules in force: minPoints=4 confirmFrames=3 confirmHits=2 ...`.
      Write down the version and git id the board reports.
      [Details](#bench-tests-at-home)
- [ ] **1. H1 DSP scoring**, 2 minutes of swinging a club in front of the
      unit. [Details](#h1-dsp-scoring)
- [ ] **2. H2 Frame time**, three runs of 60 s of swinging.
      [Details](#h2-frame-time)
- [ ] **3. H3 Near-miss log**, one slow swing that does not fire.
      [Details](#h3-near-miss-log)
- [ ] **4. H4 OPS speed trigger on a wire**, 10 practice swings.
      [Details](#h4-ops-speed-trigger-on-a-wire)
- [ ] **5. Radar height.** Measure floor → antenna centre on this unit and
      put it in the launcher. The 0.04 m there was never measured.
      [Details](#measure)
- [ ] **6. Can calibration.** Still not saved.
      [Details](#iwr-azimuth-re-measure-with-the-can-then-save)
- [ ] **7. Light for the camera.** A lamp that can stand beside the unit and
      light the ball. [Details](#camera-light-and-picture)
- [ ] **8. Pi.** Old sessions copied off, at least 10 GB free, clock
      synchronised. [Details](#pi-logs-that-survive-a-reboot)
- [ ] **9. Pack.** Tape measure, laser, alignment stick, inclinometer, lamp,
      the jumper wire for the OPS pin, the shot sheet, balls, tees, driver,
      7-iron and wedge.

### In the studio: set up

- [ ] **10. Place the unit** where it stood on 2026-12-25, on the floor
      beside the TrackMan, square to TrackMan's target line. Ball at
      **1.80 m**. [Details](#placement)
- [ ] **11. Measure** tee and net from the enclosure front, the ball height
      on the mat **and** on the driver tee, and the tilt. Write down every
      raw reading. [Details](#measure)
- [ ] **12. Launcher:** the measured values,
      `--iwr6843-self-trigger-snr 3.0`, `--debug`,
      `--session-location studio`. [Details](#start-and-check)
- [ ] **13. Start** OpenFlight from the desktop icon and the pin logger
      (`session_tools/gpio_j3_logger.sh`).
- [ ] **14. S1 Empty bay:** 3 minutes each at SNR 3, 2 and 1, ball on the
      tee, nobody inside. Then back to SNR 3. [Details](#s1-empty-bay)
- [ ] **15. Lamp on,** then check the camera preview: the kiosk must not
      report insufficient lighting.
- [ ] **16. One test shot:** OPS speed, IWR dump and camera clip saved, the
      debug panel shows the shot's diagnostics, and TrackMan shows the shot.
      Note both clocks' times for it.

### In the studio: the blocks, in order

One golfer per block. Restart the kiosk between blocks, so each block has its
own session file.

- [ ] **A. Non-shots, SNR 3, no ball hit:** 10 air swings over an empty tee,
      10 practice swings beside a teed ball, 10 practice swings over the
      teed ball, 10 waggles at address, 5 stopped takeaways, walking past the
      unit twice. Every fire here is false. [Details](#block-a-non-shots)
- [ ] **B. 1.0.7 against 1.0.6, 7-iron, SNR 3, 1.80 m:** 25 shots by the
      golfer of 2026-12-25 on the new rules, then 25 on the rules before
      (restart with the two flags). Mark each shot on time, early, backswing
      or lost.
      [Details](#block-b-107-against-106)
- [ ] **C. Address routine, 7-iron, SNR 3:** 10 shots after standing still
      for three seconds, then 10 with the normal waggle.
      [Details](#block-c-address-routine)
- [ ] **D. SNR 2 against 3, 7-iron, same golfer:** 20 shots at SNR 2, to set
      beside block B's 25 at SNR 3. [Details](#block-d-snr-2-against-3)
- [ ] **E. OPS speed trigger:** kiosk in `--trigger hardware`, 10 practice
      swings, then 15 shots with the 7-iron.
      [Details](#block-e-ops-speed-trigger-with-shots)
- [ ] **J. OPS trigger freezes the IWR (if time, after E):** the clone of
      openflight #531, `--trigger hardware --iwr6843-ops-freeze --debug`,
      15 shots with the 7-iron.
      [Details](#block-j-ops-trigger-freezes-the-iwr)
- [ ] **K. Both triggers side by side (if time):** the clone of openflight
      #521, `--trigger hardware --iwr6843-self-trigger --debug`, 20 shots,
      then 10 practice swings.
      [Details](#block-k-both-triggers-side-by-side)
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
- After each block, look at the kiosk log for rejected triggers. If a shot
  was missed, write the trigger number that followed it on the sheet (with
  openflight #507 on the Pi the kiosk logs its near miss by itself), or
  read the near-miss log by hand (step H3 says how).

### Back home

- [ ] **17. Copy everything off the Pi** before powering it down: session
      logs, `iwr6843/`, `terminal_logs/`, the camera folder, the launcher,
      the pin log (`ops_j3_*.log`) and the near-miss notes.
- [ ] **18. TrackMan export** through SwingSync.
- [ ] **19. Pair and count** with `pair_trackman.py` from the
      [2026-12-25 report](reports/studio-session-2026-12-25/README.md).
      [Details](#after-the-session)
- [ ] **20. Publish** the session as a release, and post block B's counts in
      [openflight #500](https://github.com/open-flight/openflight/issues/500).

### Testing with Mathijs

Mathijs tests the IWR firmware builds on his rig; the development stays here.

- **His rig as a second one for 1.0.7.** The same three counts as here:
  empty-room fires at SNR 1, 2 and 3, the non-shots of block A, and a block
  of shots with notes saying which swings were shots.
- **Missed shots.** After each one, `triggerLog nearmiss` with the kiosk
  stopped.
- **Where the code goes.** A branch off `feat/iwr-self-trigger` in
  open-flight/openflight. Quote the firmware version and git id in every
  report.

---

Everything below explains the steps above.

## Bench tests at home

None of these needs the studio, a ball, a net or a real swing. H1 and H2
need movement the trigger can track: wave a club slowly back and forth
through the spot where the ball would sit, about 1.8 m in front of the
unit, while they run. An empty room gives the rules nothing to do. A club is
best because its metal head reflects strongly; a broom handle or an arm has
not been measured. If H2's table shows no club-track time, the unit did not
see the object: repeat with a club. Stop the kiosk first; it owns the
radar's port.

**Flash 1.1.0** as described under "Flash From The Raspberry Pi" in
[the firmware guide](https://github.com/open-flight/openflight/blob/feat/iwr-self-trigger/docs/development/firmware.md#flash-from-the-raspberry-pi).
The image is `firmware/releases/openflight_iwr6843_v1.1.0.bin` in the
openflight checkout. Then run the board's own test suite once; its new
check sets both trigger rules, reads them back and restores the defaults:

```bash
cd ~/openflight
.venv/bin/python scripts/hardware-test/test_iwr_firmware.py
```

Then start the kiosk once with `--iwr6843-club-min-points 3
--iwr6843-leave-confirm 0` added and check that its log says
`Trigger rules in force (changed from the firmware's by the kiosk flags):
minPoints=3 confirmFrames=0 ...`. That is the way back block B uses, so it
has to work before the studio. Write down the suite's pass and fail lines.

### H1: DSP scoring

- **Question.** The board scores the trigger's range bins on its DSP core by
  default. Does that run without errors on this board? No board
  result is recorded yet
  ([openflight #489](https://github.com/open-flight/openflight/issues/489)).
- **Do.** Swing in front of the unit for the two minutes it asks for:

  ```bash
  cd ~/openflight
  .venv/bin/python scripts/hardware-test/iwr6843_dsp_probe.py --acceptance --seconds 60
  ```

- **Write down.** The whole output, and the exit status (`echo $?`).
- **Result that settles it.** Exit status 0: every ping answered, no mismatch
  between the two cores, no fallback, no dropped or stale frame. Anything
  else goes in #489 with the output.

### H2: Frame time

- **Question.** How much of a 2 ms frame does the trigger's work take, and
  does the ball detector take time the trigger needs?
- **Do.** Three runs of 60 s, swinging in each:

  ```bash
  .venv/bin/python scripts/hardware-test/iwr6843_frame_budget.py --save ~/frame-budget
  ```

- **Write down.** The table it prints and its last line. Keep the
  `~/frame-budget` folder.
- **Result that settles it.** The stages' total against the 2,000 µs frame in
  each mode, and whether frames are late or dropped only with the ball
  detector on or following. Post the table in
  [openflight #428](https://github.com/open-flight/openflight/issues/428).
- **If there is time:** the same script with
  `--config config/iwr6843_l3dump_adaptive_64f2ms_53bin_a16_window_hann.cfg`.
  It says whether the Adaptive16 profile keeps up at 2 ms at all
  ([openflight #498](https://github.com/open-flight/openflight/issues/498)).

### H3: Near-miss log

- **Question.** After a swing the trigger did not fire on, does the board
  hold a record of it, and is the record still there once the kiosk has been
  stopped? Whether it survives the kiosk's stop has not been checked.
- **Do, with openflight #507 on the Pi.** Start the kiosk as for a session.
  Swing slowly past the tee, slow enough that nothing fires. Stop the
  kiosk. Look in the kiosk log for a `Swing without a fire at stop` line,
  and in the session log for an `iwr6843_near_miss` entry with
  `"source": "stop"`. Then do it once more with a swing that does fire
  after the slow one: the entry then has `"source": "capture"`.
- **Do, without it.** Start the kiosk as for a session. Swing slowly past
  the tee, slow enough that nothing fires. Stop the kiosk, then:

  ```bash
  cd ~/openflight
  .venv/bin/python -c "
  from openflight.iwr6843.driver import IWR6843Radar
  with IWR6843Radar() as radar:
      print(radar.cmd('triggerLog nearmiss', 2.0))"
  ```

- **Write down.** The log lines and the entry, or the reply.
- **Result that settles it.** With #507: an entry for the slow swing in the
  session log means missed shots record themselves in the studio, and the
  sheet only needs the shot and the trigger number that followed it. No
  entry and no `Swing without a fire` line means the read does not work on
  a board; say so in the pull request and read by hand. By hand: a
  `nearrange` or `nearleave` line for the swing means the log can be read
  between blocks in the studio. `held=0` means the kiosk's stop clears it;
  say so in
  [openflight #492](https://github.com/open-flight/openflight/issues/492),
  and in the studio note missed shots on the sheet only.

The board keeps the last three swings it did not fire on. By hand, read it
after a missed shot, not at the end of the day. With #507 the kiosk reads it
at every fire, so only more than three misses in a row between two fires
lose a record.

### H4: OPS speed trigger on a wire

- **Question.** When the OPS triggers itself on speed, does its detection
  output (J3 pin 1) move at that moment? It moved 0.17 ms after a freeze the
  Pi commanded (2026-11-01); nobody has looked at it on the OPS's own
  trigger. And does a practice swing fire the OPS, as its speed-only reading
  suggests?
- **Do.**
  - Check the OPS firmware: it must be 1.3.2 or later for this mode. Send
    `?V` on its port.
  - Wire J3 pin 1 to the Pi's pin 12 (GPIO18), as on 2026-11-01, and start
    the logger: `session_tools/gpio_j3_logger.sh`.
  - Start the kiosk with `--trigger hardware` and without
    `--iwr6843-self-trigger` (the kiosk does not run the two together).
    Check first that it starts with your launcher's other flags.
  - 10 practice swings in front of the unit, one every 10 s, then walk past
    it twice.
- **Write down.** For each swing: did the kiosk log a hardware capture, and
  was it accepted or rejected. Keep the pin log.
- **Result that settles it.**
  - An edge in the pin log at each capture: the wire works, and block E can
    time it against impact. No edges: the path needs another signal, and
    block E only measures the timing from the OPS's own data.
  - How many of the 10 practice swings fired, and how many the kiosk
    accepted as shots. The kiosk only asks for some outbound speed of 35 mph
    or more, which a club alone has.

## Work before the session

None of this needs the studio. Every dump of 2026-12-25 carries the board's
fire record, and the paired table says which fires were early.

| What | Data | Question |
| --- | --- | --- |
| A way back on a running board | none: firmware work | Built as firmware 1.1.0: a command for the `leave` rule's confirmation, one for the club-point count, and two kiosk flags ([openflight #491](https://github.com/open-flight/openflight/issues/491)). Merged in [openflight #506](https://github.com/open-flight/openflight/pull/506), not on a board yet. |
| Near-miss log in the session log | none: kiosk work | Built: the kiosk reads the log after every capture and when it stops, so H3's hand step is not needed ([openflight #492](https://github.com/open-flight/openflight/issues/492), [openflight #507](https://github.com/open-flight/openflight/pull/507)). Merged, not on a board yet. |
| Backswing fires | 8 dumps of 2026-12-25 (`backswing`): 4 on `leave`, 3 on `range`/`crossing`, 1 without a record | Which of them still fire in the 1.0.7 replay, and on what? |
| Lost shots | 13 TrackMan shots of the main session: 7 with a rejected trigger, 6 with none | How many fell inside the read-back of the fire before ([openflight #495](https://github.com/open-flight/openflight/issues/495))? |
| Driver half-speed readings | 9 OPS captures, raw I/Q in the session logs | Where is the ball's peak in the spectrum, and what was picked instead ([openflight #393](https://github.com/open-flight/openflight/issues/393))? |
| Club speed bias | all on-time shots | 7-iron 6 mph low, wedge 6 mph high, driver 28 mph low ([openflight #309](https://github.com/open-flight/openflight/issues/309)) |
| Pi launch angle on the 7-iron | 10 shots, 5.4° low, sd 1.8° | Does a replay with the measured radar height move it? The wedge is not low, so one height error may not explain both. |
| OPS transmit power | none yet | The kiosk sets level 3 at start and the debug panel has a TX Power control. Check at home that it takes effect in rolling-buffer mode; if it does, block G gets a second half at lower power. |

## At home, before the session

### IWR azimuth: re-measure with the can, then save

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

| Flag | Measure | 2026-12-25 |
| --- | --- | --- |
| `--iwr6843-tee-m` | Tape from the **enclosure front** (at antenna height, not the bottom lip) → ball centre, horizontal. Enter the reading as it is; the software adds the array depth. | 1.80, then 2.00 |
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
- [ ] **Empty bay:** test [S1](#s1-empty-bay), 3 minutes at each SNR.
- [ ] The pin logger is running: `session_tools/gpio_j3_logger.sh` prints
      its log's path.
- [ ] At least ~10 GB free (`df -h /`).
- [ ] One test shot: OPS I/Q, IWR dump and camera clip all present, the
      session log's `trigger_offset_ms` reads about 68, and TrackMan shows the
      shot.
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
- [ ] Ball **1.80 m** from the enclosure front for blocks A to E, **2.00 m**
      for block F. The standard distance is not decided
      ([openflight #385](https://github.com/open-flight/openflight/issues/385));
      both are being compared. Move the ball, not the unit, and re-tape after
      every move.
- [ ] Do not move the unit during a block. If it is moved or re-aimed, write
      down the time and the TrackMan shot number: on 2026-12-25 the placement
      was corrected mid-block and the shot it happened on is not known.

## S1: Empty bay

- **Question.** How often does firmware 1.0.7 fire with nobody in the bay?
  On 1.0.6 SNR 1 fired 14 times in 3 minutes and SNR 2 and 3 not at all. A
  floor per bin
  ([openflight #424](https://github.com/open-flight/openflight/issues/424))
  is only worth building if 1.0.7 still fires here.
- **Do.** Ball on the tee, nobody inside, 3 minutes each at SNR 3, SNR 2 and
  SNR 1. Restart the kiosk for each. End on SNR 3.
- **Write down.** The fires per run, and the start time of each run. Each
  fire is one `[IWR6843] Capture #N complete` line in the kiosk log.
- **Result that settles it.** Fires per minute at each SNR. Zero at SNR 1
  means the stricter rules are enough for an empty bay. If SNR 3 fires at
  all, raise it by 1 and write that down: every block then runs at that SNR.

## Block A: non-shots

- **Question.** Which movements without a ball fire the trigger on 1.0.7,
  and what does the board say about each fire? No TrackMan session has any
  non-shots, and Cobae's set has four.
- **Do.** SNR 3, `--debug`. Say what each one is before doing it and leave
  10 s between them, so a fire's read-back does not hide the next one:
  - 10 air swings over an empty tee;
  - 10 practice swings beside a teed ball;
  - 10 practice swings over the teed ball, not touching it
    ([openflight #499](https://github.com/open-flight/openflight/issues/499));
  - 10 waggles at address;
  - 5 stopped takeaways;
  - walking past the unit twice.
- **Write down.** On the sheet, in order: what it was, and whether the kiosk
  showed a shot, a rejected trigger or nothing.
- **Result that settles it.** Fires per kind of movement, out of its count.
  Every fire is false, and TrackMan showing nothing confirms that no ball
  left. For each fire: the fire rule and the board's no-ball verdict
  ([openflight #425](https://github.com/open-flight/openflight/issues/425)),
  which passed 4 of 4 practice swings as shots on Cobae's set.

## Block B: 1.0.7 against 1.0.6

The main test of the day
([openflight #500](https://github.com/open-flight/openflight/issues/500)).

- **Question.** Does 1.0.7 fire early less often than 1.0.6 did, and does it
  lose shots doing so? Replay says fewer wrong fires and at most 4 of 38
  on-time shots lost on the 2026-12-25 captures; a replay cannot see a shot
  the board never fired on.
- **Do.** Everything as in the main session of 2026-12-25: the same golfer,
  7-iron, ball at 1.80 m, SNR 3, `--debug`. 25 shots on the new rules (no
  flags). Then restart the kiosk with `--iwr6843-club-min-points 3
  --iwr6843-leave-confirm 0`, check the log line `Trigger rules in force`,
  and hit 25 more: those run on the rules before 1.0.7. Restart without the
  flags afterwards. After each shot look at the debug panel's line for
  impact against the trigger.
- **Write down.** Per shot: TrackMan's number, and one of
  - **on time**: the kiosk shows the shot with a ball speed;
  - **early**: the kiosk shows a shot or a rejected trigger before impact
    (the panel says early, or the board says no ball);
  - **backswing**: it fired during the takeaway;
  - **lost**: TrackMan has the shot and the kiosk shows nothing.

  After a lost shot, write down the trigger number that follows it. Without
  openflight #507 on the Pi, read the near-miss log (step H3) before the
  next swing if H3 showed it can be read.
- **Result that settles it.** Against 2026-12-25 on firmware 1.0.6:

  | Count | 1.0.6 on 2026-12-25 | In 25 shots, 1.0.6's rate would give |
  | --- | --- | --- |
  | Early or backswing | 24 of 62 paired shots | about 10 |
  | Lost (rejected trigger or none) | 13 of 51 TrackMan shots | about 6 |

  The 2026-12-25 counts cover the 7-iron, the driver and the sand wedge
  together. A rule of thumb for 25 shots: 3 or fewer early or backswing fires says the
  new rules work on the board; 8 or more says they do not; in between, hit 25
  more. More than 6 lost says the new rules cost shots. The second 25, on
  the rules before, are the same-day comparison: the same four counts side
  by side say more than either set against 2026-12-25.
- **If the new rules lose shots.** Hit 10 more with only
  `--iwr6843-leave-confirm 0`, then 10 with only
  `--iwr6843-club-min-points 3`. Which one brings the shots back says which
  rule is too strict. Without firmware 1.1.0 the way back is flashing
  1.0.6, which takes the time of blocks F and G.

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
  skip this block.

## Block D: SNR 2 against 3

- **Question.** Does SNR 2 give more on-time triggers than SNR 3 for the
  same golfer? On 2026-12-25 the SNR 2 block had a slower golfer and topped
  drives, so it could not be compared.
- **Do.** The golfer and club of block B, SNR 2, restart, 3 minutes of empty
  bay if S1 did not cover it, then 20 shots.
- **Write down.** Per shot, the same four marks.
- **Result that settles it.** The four counts and the share of `leave` fires
  at SNR 2, beside block B's at SNR 3. Use the better one for blocks F and G.

## Block E: OPS speed trigger with shots

- **Question.** When does the OPS's own speed trigger fire against impact,
  and how much does that vary from shot to shot? It decides whether that
  trigger could freeze the IWR
  ([openflight #494](https://github.com/open-flight/openflight/issues/494)):
  the IWR's 48 ms capture holds the shot only if the freeze comes within
  about 18 ms after impact and not long before it.
- **Do.** Kiosk in `--trigger hardware` without `--iwr6843-self-trigger`, as
  in H4, with the pin logger running.
  - 10 practice swings beside the teed ball, 10 s apart.
  - 15 shots with the 7-iron.
- **Write down.** Per swing: what it was, TrackMan's number for the shots,
  and whether the kiosk showed a shot, a rejected capture or nothing.
- **Result that settles it.**
  - Per shot, `impact_offset_from_trigger_ms` from the session log: the
    middle value and the spread. A spread of a few milliseconds makes the
    path worth building; tens of milliseconds do not fit the 48 ms capture.
  - Practice swings that fired, and how many the kiosk showed as shots.
  - Shots the OPS did not trigger on at all.
- **Skip it** if H4 found the OPS firmware too old or the kiosk would not
  start in this mode.

## Block J: OPS trigger freezes the IWR

- **Question.** Does the IWR's capture hold the shot when the OPS's own
  trigger freezes it through the Pi, and is the launch angle the Pi reads
  from it right?
  ([openflight #531](https://github.com/open-flight/openflight/pull/531),
  draft, for
  [openflight #494](https://github.com/open-flight/openflight/issues/494).)
- **Before.** The pull request's branch in its own clone on the Pi, built
  there. Run block E first: its `impact_offset_from_trigger_ms` says when the
  OPS fires against impact, which decides whether this can work at all.
- **Do.** Start the clone's kiosk with your usual radar flags, without
  `--iwr6843-self-trigger`, and with
  `--trigger hardware --iwr6843-ops-freeze --debug`.
  - First, one fire (a hand past the radar is enough) and read the kiosk
    log for `[OPS] Output before the capture, <n> ms before its first
    bytes`. The OPS here runs firmware 1.3.3, which OmniPreSense said sends
    a message the moment it triggers; nobody has recorded it. Write the
    line down, or that it is absent. A message that arrives at the trigger
    is a better moment to freeze on than the one this block tests.
  - Read the start-up line `[IWR6843] OPS freeze: ...`. It says how long
    before and after impact the OPS may fire for the capture to hold the
    shot.
  - 15 shots with the 7-iron. Wait for each shot to show (the capture is
    read back every time, 7-10 s).
  - If fewer than half the shots get a launch angle and there is time:
    restart with
    `--iwr6843-config config/iwr6843_l3dump_wide_24f3ms_53bin_iq16_window_hann.cfg`
    (a capture of 72 ms instead of 48) and hit 15 more.
- **Write down.** TrackMan's number and launch angle for each shot, and
  whether the kiosk showed a launch angle.
- **Result that settles it.**
  - Per shot, from the kiosk log: `OPS trigger -> IWR freeze: <n> ms` and
    `impact in the IWR's ring: <n> ms into its 48 ms`, or `not found`.
  - Shots with a launch angle out of 15, and each angle against TrackMan's.
  - Shots with ball speed and with spin out of 15, beside block E's: the OPS
    keeps 30 ms after its trigger here, against 111 ms in block E.
- **Skip it** if block E shows the OPS firing more than about 45 ms before
  impact, or with a spread of tens of milliseconds. Between 23 and 45 ms
  before impact, start on the 3 ms profile: by arithmetic the 2 ms capture
  holds a shot the OPS fires on from 23 ms before impact to 9 ms after it,
  and the 3 ms one from 46 ms before to 10 ms after.

## Block K: both triggers side by side

- **Question.** How many shots get a launch angle when each radar triggers
  itself, and how far apart do the two triggers fire?
  ([openflight #521](https://github.com/open-flight/openflight/pull/521),
  draft, for
  [openflight #520](https://github.com/open-flight/openflight/issues/520).)
- **Before.** The pull request's branch in its own clone on the Pi, built
  there.
- **Do.** Start the clone's kiosk with your usual radar flags and
  `--trigger hardware --iwr6843-self-trigger --debug`.
  - 20 shots with the 7-iron.
  - 10 practice swings beside the teed ball, 10 s apart.
- **Write down.** Per swing: what it was, TrackMan's number for the shots,
  and whether the kiosk showed a shot with a launch angle, a shot without
  one, or nothing.
- **Result that settles it.**
  - Shots with and without a launch angle out of 20, beside block B's count
    of lost shots on the same rules.
  - `OPS trigger -> IWR fire: <n> ms` per paired shot: the middle value and
    the spread. The kiosk pairs captures up to 0.75 s apart.
  - Practice swings shown as shots out of 10.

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
it saves a clip for **every** trigger the IWR accepts, real or not. A clip that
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
      `trigger_offset_ms`. At S#16 it is 68 at 30 kS/s and 102 at 20 kS/s.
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
- [ ] Block B: the four counts beside 2026-12-25's, posted in
      [openflight #500](https://github.com/open-flight/openflight/issues/500)
      with the firmware's version and git id.
- [ ] Block E and H4: the spread of `impact_offset_from_trigger_ms`, the
      practice swings that fired, and what the pin log shows, posted in
      [openflight #494](https://github.com/open-flight/openflight/issues/494).
- [ ] H1 and H2: the outputs posted in openflight #489 and #428.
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
