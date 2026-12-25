# Next studio tests

What to run on the next studio visit, from the
[2026-12-25 session](reports/studio-session-2026-12-25/README.md) (81 TrackMan
shots on IWR firmware 1.0.6) and from
[Cobae's 2026-12-15 garage set](reports/cobae-garage-2026-12-15/README.md).
Change one thing per block, 15-20 shots each, and write down TrackMan's shot
number for every swing, hit or not.

**What 2026-12-25 changed (updated 2026-12-25):**

- **The trigger fires early, and that is now the main loss.** Of 62 shots
  paired with TrackMan, 38 triggers were on time, 16 came 23-69 ms early and
  8 came about 0.8 s early, in the backswing. The early ones lose the IWR
  ball and the launch angle; the backswing ones lose everything. 15 of the 16
  `leave`-rule fires were early. 2026-11-01 saw the same three groups.
- **Shots are lost while a capture is read back.** In the main session
  TrackMan saw 51 shots and OpenFlight logged 38. A false or early fire costs
  the swing that follows (7-10 s with `--debug`).
- **Self-trigger SNR 1 fires on its own in the bay** (14 times in 3 minutes).
  SNR 2 and 3 were quiet. Start at 3 and check the empty bay first. The old
  plan's "SNR stays 1" is withdrawn.
- **With an on-time trigger the OPS ball speed is right on irons and wedges**
  (within 1.2 mph), next to the TrackMan. So the interference block is dropped.
- **The driver is wrong in its own way:** 9 of 22 on-time driver shots read
  low, five of them at half the true speed, at 1.8 m and at 2.0 m alike. Club
  speed reads 28 mph low.
- **The ball detector did not find the ball** (locks at bins 32-72 for a ball
  at bin 41). Its blocks are dropped.
- **The no-ball verdict is not ready to act on.** It called 27 of 62 real
  shots "no ball", and on Cobae's set it passed 4 of 4 practice swings as
  shots. The veto block is dropped until that changes.
- **The camera was too dark** to analyse a single shot. Bring light.
- **Still owed from the last plan:** the non-shots block, and the 7-iron and
  wedge at 2.0 m. The SNR 2 block had another golfer, so SNR 2 against 3 is
  still open.

**Settled, so not repeated:**

- The OPS buffer split: the kiosk default is S#16 and it held. Test 1 is gone.
- `--debug` on in every block (no `.l3dump` without it), except the optional
  last one.
- The tee distance is not decided, about 1.8-2.0 m
  ([openflight #385](https://github.com/open-flight/openflight/issues/385)).
  In this bay the unit cannot slide back, so the ball is moved instead.

```mermaid
flowchart LR
  subgraph home["At home"]
    A0["Replay the early fires,<br/>bring a fix if there is one"] --> A1["Radar height, can azimuth,<br/>lamp, disk, clock"]
  end
  subgraph studio["Studio"]
    B["Measure, SNR 3,<br/>empty bay 60 s"] --> N["A: non-shots"] --> R["B: address routine"]
    R --> S["C: SNR 2 against 3"] --> D["D: 7-iron and wedge at 2.0 m"] --> E["E: driver on a tee"]
  end
  subgraph after["Afterwards"]
    C["Copy everything<br/>off the Pi"] --> P["Pair with TrackMan"] --> Q["Publish"]
  end
  home --> studio --> after
```

## Step by step

The short version. Tick the steps off as you go; each links to the details
further down.

### Days before, at home

- [ ] **0. Software.** Pi on `feat/iwr-self-trigger` (`ecccd8e2` or later),
      IWR firmware 1.0.6 or later. The kiosk log shows
      `[IWR6843] Firmware 1.0.6` and no "flash" warning. If a firmware with a
      trigger fix exists by then, flash it and write down its version and git
      id. [Details](#work-before-the-session)
- [ ] **1. Radar height.** Measure floor → antenna centre on this unit and
      put it in the launcher. The 0.04 m there was never measured.
      [Details](#measure)
- [ ] **2. Can calibration.** Still not saved.
      [Details](#iwr-azimuth-re-measure-with-the-can-then-save)
- [ ] **3. Light for the camera.** A lamp that can stand beside the unit and
      light the ball. [Details](#camera-light-and-picture)
- [ ] **4. Pi.** Old sessions copied off, at least 10 GB free, clock
      synchronised. [Details](#pi-logs-that-survive-a-reboot)
- [ ] **5. Pack.** Tape measure, laser, alignment stick, inclinometer, lamp,
      the shot sheet, balls, tees, driver, 7-iron and wedge.

### In the studio: set up

- [ ] **6. Place the unit** where it stood on 2026-12-25, on the floor beside
      the TrackMan, square to TrackMan's target line. Ball at **1.80 m**.
      [Details](#placement)
- [ ] **7. Measure** tee and net from the enclosure front, the ball height on
      the mat **and** on the driver tee, and the tilt. Write down every raw
      reading. [Details](#measure)
- [ ] **8. Launcher:** the measured values, `--iwr6843-self-trigger-snr 3.0`,
      `--debug`, `--session-location studio`. [Details](#start-and-check)
- [ ] **9. Start** OpenFlight from the desktop icon.
- [ ] **10. Empty bay, 60 s,** ball on the tee, nobody inside. It must not
      fire. If it does, raise the SNR by 1 and repeat.
- [ ] **11. Lamp on,** then check the camera preview: the kiosk must not
      report insufficient lighting.
- [ ] **12. One test shot:** OPS speed, IWR dump and camera clip saved, and
      TrackMan shows the shot. Note both clocks' times for it.

### In the studio: the blocks, in order

One golfer per block. Restart the kiosk between blocks, so each block has its
own session file.

- [ ] **A. Non-shots, SNR 3, no ball hit:** 10 air swings over an empty tee,
      10 practice swings beside a teed ball, 10 waggles at address, 5 stopped
      takeaways, walking past the unit twice. Every fire here is false.
      [Details](#block-a-non-shots)
- [ ] **B. Address routine, 7-iron, SNR 3:** 10 shots after standing still
      for three seconds, then 10 with the normal waggle.
      [Details](#block-b-address-routine)
- [ ] **C. SNR 2 against 3, 7-iron, same golfer:** 20 shots at SNR 3, restart,
      20 at SNR 2. [Details](#block-c-snr-2-against-3)
- [ ] **D. 2.0 m, 7-iron then sand wedge:** move the ball, re-tape, set
      `--iwr6843-tee-m`, 15 shots each at the SNR picked in C.
      [Details](#block-d-20-m)
- [ ] **E. Driver on a tee:** set `--iwr6843-ball-height-m` to the teed ball,
      15 shots. Compare the OPS ball speed with TrackMan on every shot and
      mark each misread. [Details](#block-e-driver-on-a-tee)
- [ ] **F. Only if a trigger fix was flashed:** repeat C's 20 shots at SNR 3
      with it.
- [ ] **G. If there is time:** 10 low punches and 10 chips with the wedge
      (slow balls for the ball search), then 15 shots without `--debug` to
      count how many shots the read-back costs.

All day:

- Write TrackMan's shot number on the sheet for every swing, and what it was:
  shot, air swing, waggle, or a shot OpenFlight did not show.
- Switch the club in TrackMan when you switch it in the kiosk.
- Wait until the kiosk shows the shot before the next swing (7-10 s).
- After each block, look at the kiosk log for rejected triggers.

### Back home

- [ ] **13. Copy everything off the Pi** before powering it down: session
      logs, `iwr6843/`, `terminal_logs/`, the camera folder, the launcher.
- [ ] **14. TrackMan export** through SwingSync.
- [ ] **15. Pair and count** with `pair_trackman.py` from the
      [2026-12-25 report](reports/studio-session-2026-12-25/README.md).
      [Details](#after-the-session)
- [ ] **16. Publish** the session as a release.

### Testing with Mathijs

Mathijs tests the IWR firmware builds on his rig; the development stays here.

- **His rig as a second one.** Empty-room and waggle counts at SNR 1, 2 and 3
  on firmware 1.0.6, with `--debug`, so each false fire keeps its record.
- **Early fires.** The same count as here: for each real shot, the OPS's
  `impact_offset_from_trigger_ms` and the fire rule.
- **Where the code goes.** A branch off `feat/iwr-self-trigger` in
  open-flight/openflight. Bump the firmware version and quote the git id in
  every report.

---

Everything below explains the steps above.

## Work before the session

None of this needs the studio. Every dump of 2026-12-25 carries the board's
fire record, and the paired table says which fires were early.

| What | Data | Question |
| --- | --- | --- |
| Early `leave` fires | 11 dumps of 2026-12-25 (`trigger_timing` = `early`, `fire_source` = `leave`), Cobae's Rec 6 | What did the rule take for the ball 23-69 ms before impact? On Cobae's Rec 6 the replay fires 11 frames later than the board, so the replay must reproduce the fire first. |
| Backswing fires | 8 dumps (`backswing`): 4 on `leave`, 3 on `range`/`crossing`, 1 without a record | Which track fired them 0.8 s before impact? |
| Lost shots | 13 TrackMan shots of the main session: 7 with a rejected trigger, 6 with none | How many fell inside the read-back of the fire before ([openflight #427](https://github.com/open-flight/openflight/issues/427))? |
| Driver half-speed readings | 9 OPS captures, raw I/Q in the session logs | Where is the ball's peak in the spectrum, and what was picked instead ([openflight #393](https://github.com/open-flight/openflight/issues/393))? |
| Club speed bias | all on-time shots | 7-iron 6 mph low, wedge 6 mph high, driver 28 mph low ([openflight #309](https://github.com/open-flight/openflight/issues/309)) |
| No-ball verdict | 27 real shots called "no ball"; Cobae's 4 practice swings passed | It needs the early fires fixed first, then a rule that survives the follow-through ([openflight #425](https://github.com/open-flight/openflight/issues/425)) |
| Pi launch angle on the 7-iron | 10 shots, 5.4° low, sd 1.8° | Does a replay with the measured radar height move it? The wedge is not low, so one height error may not explain both. |
| SNR picked by the unit | the empty-bay runs at SNR 1, 2, 3 | A floor measured at startup instead of a fixed number ([openflight #424](https://github.com/open-flight/openflight/issues/424)) |
| OPS transmit power | none yet | The kiosk sets level 3 at start and the debug panel has a TX Power control. Check at home that it takes effect in rolling-buffer mode; if it does, block E gets a second half at lower power. |
| Shot feedback in the kiosk | every shot of 2026-12-25 | The debug panel shows the OPS side only. Per shot it should also say: impact against the trigger (early or on time), the fire rule, whether the IWR saw the ball, where the launch angle came from and why one was withheld, the board's verdict, the share of clipped OPS samples, and a warning when the smash factor is not believable. A rejected trigger and the read-back time should be visible too. All of it is already in the session log. |

If one of these gives a firmware or a setting to try, it comes to the session
as block F. The kiosk feedback matters most for the day itself: with it, the
early fires would have shown after five shots instead of at home.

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
- [ ] The kiosk log shows `[IWR6843] Firmware` with the version you expect,
      `[IWR6843] Calibration:` with the saved file, and the self-trigger line
      with the tee bin and SNR you set.
- [ ] The `Not measured for this setup` warning lists only what you really
      did not measure.
- [ ] **Empty bay, 60 s:** ball on the tee, nobody inside. Count the
      `self-trigger fired` lines; it should be 0. On 2026-12-25 SNR 3 and
      SNR 2 gave 0, SNR 1 gave about five a minute.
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
- [ ] Ball **1.80 m** from the enclosure front for blocks A to C, **2.00 m**
      for block D. The standard distance is not decided
      ([openflight #385](https://github.com/open-flight/openflight/issues/385));
      both are being compared. Move the ball, not the unit, and re-tape after
      every move.
- [ ] Do not move the unit during a block. If it is moved or re-aimed, write
      down the time and the TrackMan shot number: on 2026-12-25 the placement
      was corrected mid-block and the shot it happened on is not known.

## Block A: non-shots

The practice-swing work needs captures that must not be shots, with a
reference beside them. Cobae's set has four; no TrackMan session has any.

- Kiosk settings as for the shots (SNR 3, `--debug`).
- Say what each one is before doing it and write it down in order: 10 air
  swings over an empty tee, 10 practice swings beside a teed ball, 10 waggles
  at address, 5 stopped takeaways, walking past the unit twice.
- Leave 10 s between them, so a fire's read-back does not hide the next one.
- Every fire is false. Each carries its fire record, and TrackMan showing
  nothing confirms that no ball left.
- What it feeds: the no-ball verdict
  ([openflight #425](https://github.com/open-flight/openflight/issues/425)),
  which passed 4 of 4 practice swings as shots on Cobae's set, and the waggle
  fires ([openflight #426](https://github.com/open-flight/openflight/issues/426)).

## Block B: address routine

Eight of 62 paired shots fired about 0.8 s before impact, and 19 more
TrackMan shots had a rejected trigger or none. This block asks whether movement at
address is what sets those off.

- 7-iron, SNR 3, one golfer.
- 10 shots: address the ball, stand still for a count of three, swing.
- 10 shots: the normal routine with a waggle.
- Count per half: on time, early, backswing, lost. If the still half is
  clean, the trigger needs to ignore what happens before the takeaway.

## Block C: SNR 2 against 3

- 7-iron, the same golfer, 20 shots at SNR 3, restart, 20 at SNR 2.
- Before each half: the 60 s empty bay.
- Compare the four counts (on time, early, backswing, lost) and the share of
  `leave` fires. On 2026-12-25 the SNR 2 block had a slower golfer and topped
  drives, so it could not be compared.
- Use the better one for blocks D and E.

## Block D: 2.0 m

The 7-iron and the sand wedge were only hit at 1.8 m on 2026-12-25; the
driver misread at both distances.

- Move the ball to 2.00 m, re-tape, set `--iwr6843-tee-m 2.00`, restart, run
  the 60 s empty bay.
- 15 shots with the 7-iron, 15 with the sand wedge.
- Compare with 1.8 m: OPS ball and club speed against TrackMan, the Pi launch
  angle (7-iron 5.4° low, wedge 1.5° high at 1.8 m), and how often the board
  finds the ball.

## Block E: driver on a tee

- Set `--iwr6843-ball-height-m` to the measured height of the teed ball and
  restart.
- 15 shots, at the distance block D ended on.
- After each shot compare the kiosk's ball speed with TrackMan's. Mark the
  ones that read low, and whether they read about half.
- Note which driver it is. On 2026-12-25 two were used.
- The OPS raw I/Q of every shot is in the session log, so the misreads can be
  taken apart afterwards
  ([openflight #393](https://github.com/open-flight/openflight/issues/393)).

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
- [ ] Block E: the OPS spectrum of each misread driver shot.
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
