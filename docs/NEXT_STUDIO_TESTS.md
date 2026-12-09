# Next studio tests

What to run on the next studio visit, from the
[2026-11-01 session](reports/studio-session-2026-11-01/README.md) and
[issue #2](https://github.com/HuggeK/OpenFlight-Radar-Workbench/issues/2)
(input parameters for the recessed IWR mount, the can azimuth calibration and
the combined plan). Change one thing per block, about 15 shots each, and note
every false shot and every real shot that did not register, with its time or
shot number.

**New since 2026-12-03 (updated 2026-12-09):**

- **IWR firmware 1.0.6 and the PR 421 host.** Every fire now saves its fire
  record in the dump (version 12): why it fired, the floor and threshold,
  where it aimed, the club points. Every false trigger of the session can be
  replayed and read in the dump viewer, which is what [openflight #424](https://github.com/open-flight/openflight/issues/424), [openflight #425](https://github.com/open-flight/openflight/issues/425) and [openflight #426](https://github.com/open-flight/openflight/issues/426)
  need. Flash it at home (step 0); the Pi must run the
  [PR 421](https://github.com/open-flight/openflight/pull/421) branch, which
  reads version 12 dumps and asks for 1.0.6.
- **Trigger defaults stay as they are.** SNR stays 1: SNR 3 halves the false
  fires in replay but loses real shots ([openflight #424](https://github.com/open-flight/openflight/issues/424)). Block 0 still measures the bay.
- **Three new blocks:** an empty room (22e, [openflight #424](https://github.com/open-flight/openflight/issues/424)), the follow lead 0 vs 2
  (21b, whether the aim needs its own bin), and the non-shots (22c) now
  matter most: each fire there is a labelled false trigger with its record
  ([openflight #425](https://github.com/open-flight/openflight/issues/425) no-ball verdict, [openflight #426](https://github.com/open-flight/openflight/issues/426) waggles).
- **Write down every ball that did not register,** with its time. The board
  does not log near misses yet ([openflight #427](https://github.com/open-flight/openflight/issues/427)), so the notes are the only trace.
- **Pass the radar height** (`--iwr6843-radar-height-m`), so the session log
  records it and the dump viewer replays with it ([openflight #431](https://github.com/open-flight/openflight/issues/431)).
- **The startup warning at S#10 is expected:** the kiosk now warns when the
  self-trigger runs below `--sound-pre-trigger 16`. Test 1 is what decides it.

**From 2026-12-03, still true:**

- **Ball at 2.00 m**, taped from the enclosure front to the ball centre, the
  standard for every capture we share. Write down the exact reading.
- **`--debug` on in every block** except block 23. Without it there is no
  `.l3dump`, so nothing to replay.
- **Two new blocks:** non-shots on purpose (22c), so the replay has
  captures that must *not* fire, and an optional distance sweep at 1.7 / 2.0 /
  2.3 m (22d) for the OPS saturation and the IWR's reach.
- **Keep the IWR log tail running and saved:** the kiosk saves only the
  onboard result packet. The trigger's cause, floor and the
  `impact fit ... refined-trigger` line exist only in the terminal until the
  host saves the fire log (openflight PR 5a).
- **Afterwards:** count the OPS samples at the ADC rails per capture, and
  measure the board → `S!` → OPS delay from the GPIO logs.

```mermaid
flowchart LR
  subgraph home["At home"]
    A1["Can re-measure,<br/>then --save"] --> A2["Camera picture,<br/>OPS reset, Pi logs, disk"]
  end
  subgraph studio["Studio"]
    B["Before the first shot:<br/>measure, loggers, S#35;10"] --> T1["Test 1 at L:<br/>S#35;10 vs S#35;16"]
    T1 --> B0["Block 0 at R:<br/>SNR sweep"] --> KB["Kiosk baseline"] --> ST["Self-trigger blocks"]
    ST --> X["IWR launch and path,<br/>interference, no --debug"]
  end
  subgraph after["Afterwards"]
    C["Copy everything<br/>off the Pi"] --> D["Label camera clips<br/>and IWR dumps"] --> E["Replays and<br/>TrackMan compare"]
  end
  home --> studio --> after
```

## Step by step

The short version. Tick the steps off as you go; each links to the details
further down. Clap in front of the phone and write down the time (`date +%T`)
at the start of every block, and note every false shot and every missed shot
with its time.

### Days before, at home

- [ ] **0. IWR firmware 1.0.6 and the host.** On the Pi, check out the
      PR 421 branch (`feat/iwr-trigger-aim` on HuggeK/openflight) and
      `uv sync`. Flash `firmware/releases/openflight_iwr6843_v1.0.6.bin`
      (521,156 bytes, SHA-256 `ead2f7f9…52d4`) with `firmware/flash_iwr6843.py`
      as in the flashing guide. Start the kiosk: the log shows
      `[IWR6843] Firmware 1.0.6` and no "flash" warning. Swing once with
      `--debug`, then open the dump in the dump viewer: the **board fire**
      chip shows the record. [Details](#firmware-106-the-aim-and-the-fire-record)
- [ ] **1. Can calibration.** Laser line from the antenna centre, tape squared
      3-4-5 with its zero on the 0 cross, right side cleared, 10 min warm-up.
      Run `bash run_session.sh --line-m 1.285`, save with `--save` only if the
      checks pass, then verify on three marks without `--save`.
      [Details](#iwr-azimuth-re-measure-with-the-can-then-save)
- [ ] **2. Camera.** Lens cover off, ribbon reseated,
      `rpicam-hello --list-cameras` shows the 320×200 mode, a still looks
      right, focus locked. [Details](#camera-check-the-picture)
- [ ] **3. OPS.** Factory reset, `test_rolling_buffer_persist.py --setup`,
      power-cycle, `--test`. Then 10 min with nobody moving: no dump without
      an `S!` before it. Try `?F`, `T=-2`, `T=0` (never `A!`).
      [Details](#ops-clean-saved-settings-keep-rolling-buffer-mode-saved-for-now)
- [ ] **4. Pi.** Journal kept on disk (500 MB cap), old sessions copied off,
      at least 10 GB free. [Details](#pi-logs-that-survive-a-reboot)
- [ ] **4b. Distance check in the hallway, with the IWR.** Ball on a tee
      2.00 m from the enclosure front, taped. Start with `--debug
      --iwr6843-ball-detector on` and place the ball. The kiosk log
      (`log_tails.sh iwr`) prints a line each time the reading changes:

      ```text
      [IWR6843] Ball detector: state=locked bin=43 range=2.031 m label=too-far move=+43 cm confidence=0.93
      ```

      `range` is antenna to ball centre: it should be the tape plus the
      array depth the kiosk logs at startup, within ~1 cm (2.03 m with
      today's 0.030 m; 2.027 m once the 27 mm default from openflight PR 1 is
      on the Pi). The banner and `label` say `too-far` and ask you to move
      closer: that is the old 1.45-1.75 m ideal band; ignore it at 2.00 m. Then move the ball 10 cm closer and 10 cm further and check
      `range` follows each time. If it does, set the studio distance from this
      line instead of the tape (step 7). Copy the lines into your notes.
- [ ] **5. Pack.** Tape measure, laser, alignment stick, inclinometer, phone
      and tripod, a time sheet, balls, driver, 7-iron and wedge.

### In the studio: set up at L

- [ ] **6. Place the unit at L:** entirely to the left of TrackMan's alcove,
      ball **2.00 m** in front of it inside TrackMan's hit zone, so the OPS
      does not saturate on woods and driver, and the captures match the
      standard setup. Alignment stick
      on **TrackMan's target line** through the ball, the unit centred behind
      it and square to it (pointing along the stick). [Details](#placement)
- [ ] **7. Measure** tee and net (tape from the enclosure front), ball height
      (mat + 0.021) and tilt. Write down every raw reading.
      [Details](#measure)
- [ ] **7b. Check the distance with the IWR:** start with `--debug
      --iwr6843-ball-detector on` (as in step 4b), place the ball and read
      `[IWR6843] Ball detector: ... range=` in the log. It should be the tape
      plus the logged array depth (about 2.03 m). More than 2 cm off: move the
      unit until it reads right, then re-tape and write both down. Repeat after the move to
      R (step 16).
- [ ] **8. Launcher flags:** the measured `--iwr6843-tee-m`, `--iwr6843-net-m`,
      `--iwr6843-radar-height-m`, `--iwr6843-ball-height-m` and
      `--iwr6843-tilt-deg`, plus
      `--sound-pre-trigger 10`, `--camera-capture-post-ms 100`,
      `--iwr6843-azimuth-offset-deg 0` and `--session-location studio`.
- [ ] **9. Start** OpenFlight from the desktop icon. The log shows
      `[IWR6843] Calibration:` with the saved file. [Details](#start-and-check)
- [ ] **10. Loggers** in SSH terminals: `build_info.sh studio`,
      `gpio_j3_logger.sh` and `gpio_j3_logger.sh 17`, and the two log tails
      (`log_tails.sh iwr`, `log_tails.sh ops`).
- [ ] **11. Phone video** on for the whole session.
- [ ] **12. Camera still** at L: stick and ball in place, nobody in view,
      `curl -s http://localhost:8080/api/camera/preview.jpg -o ~/openflight_sessions/studio/ref_L_$(date +%H%M%S).jpg`.
- [ ] **13. One test shot:** OPS dump, IWR dump and camera clip all saved,
      `trigger_offset_ms` reads 42.67, and TrackMan shows the shot.

### In the studio: the tests, in order (about 15 shots each)

- [ ] **14. Test 1A at L, S#10:** 15 shots, driver, 7-iron and wedge, write down
      each club. These shots are also the IWR club-path comparison.
      [Details](#test-1-ops-buffer-split-s10-instead-of-s24)
- [ ] **15. Test 1B at L, S#16:** restart with `--sound-pre-trigger 16`, the
      same 15 shots. Go back to 10 for the rest of the day, unless club speed
      or smash got worse at 10.
- [ ] **16. Move to R** (open right side, ball still inside TrackMan's hit
      zone): repeat steps 6, 7, 12 and 13 there (`ref_R_` still), note the time.
- [ ] **17. Block 0 at R:** stop the kiosk, run `swing_trigger.py` at SNR 1.5,
      2.0 and 3.0, and fill in the table (real swings, addresses, waggles,
      stopped takeaways and downswings, whiffs, practice swings, walking
      past). Pick the SNR. [Details](#block-0-sweep-the-self-trigger-without-the-kiosk)
- [ ] **18. Kiosk baseline at R:** that SNR, no other new flag, 15 shots.
      [Details](#kiosk-baseline)
- [ ] **19. Block 1:** `--iwr6843-self-trigger-snr 3.0` (offset stays 0.2 m).
      The replay ([report](reports/trigger-replay-2026-11-30/README.md)) showed that moving the watched bin past
      the ball loses a third of the real shots, so the offset 0.4/0.6 block is
      dropped. [Details](#self-trigger-tuning)
- [ ] **20. Block 3:** `--iwr6843-veto-no-ball`.
- [ ] **21. Block 2:** `--iwr6843-ball-detector on`, then `follow`.
      *Short on time: stop the tuning here.*
- [ ] **21b. Follow lead:** `--iwr6843-ball-detector follow` with
      `--iwr6843-follow-lead-bins 0`, then `2`, 15 shots each. Lead 2 aims
      the trigger two bins short of the ball, so it should fire a little
      earlier. If it gains nothing here (and [openflight #388](https://github.com/open-flight/openflight/issues/388) does not need the time),
      the lead and the separate aim bin can go. [Details](#self-trigger-tuning)
- [ ] **22. Only if false triggers are left:** block 5 (SNR 1.5 vs 2.0);
      block 6 (ball SNR 2) only with block 2 or 3 on. No watched-bin change
      (block 4 dropped, same reason as block 1).
- [ ] **22b. Ball-track block at R, `--debug`:** 10 wedge chips, 10 full
      wedges, 5 drivers, each club and shot written down. These feed the new
      ball line search, whose misses are slow chips and balls that leave the
      dump early. [Details](#better-data-for-the-ball-line-search)
- [ ] **22c. Non-shots at R, `--debug`, kiosk settings:** 10 practice
      swings, 10 waggles, 5 stopped takeaways, 5 downswings stopped before
      the ball, walking past the unit twice. Write down each one in order with
      its time. Every fire here is a false one, and a capture that *must not*
      fire is what the replay tests are missing (none of the repo's
      recordings is a non-shot). [Details](#non-shots-on-purpose)
- [ ] **22e. Empty room at R, `--debug`, kiosk settings (SNR 1):** 5 min
      with nobody in the bay, then 5 min with you standing still at address
      without a ball. Note the start times. Every fire is false and now
      carries its record: the floor, the threshold and the strongest return
      per bin, against the clutter map ([openflight #424](https://github.com/open-flight/openflight/issues/424)). [Details](#non-shots-on-purpose)
- [ ] **22d. Distance sweep (only if there is time), `--debug`:** one short
      block each with the ball at 1.70, 2.00 and 2.30 m: 5 wedges, 5 7-irons,
      5 drivers. Re-tape and re-check the IWR range (step 7b) at each distance.
      [Details](#distance-sweep)
- [ ] **23. Block without `--debug`** at R, with the best settings.
- [ ] **24. Interference:** `T=-2`, 10 shots at R and 10 at L, only if the
      speeds have not jumped ×1.49 today.
      [Details](#ops-and-trackman-interference-robinantes-offset-theory)
- [ ] **25. Last checks:** quick double shots, walking around the unit,
      addressing and waggling without hitting. [Details](#other-checks)

All day:

- `--debug` on, and the IWR and OPS tails running into their files, in every
  block but 23.
- After every block, run `triage` on the kiosk log.
- Watch the J3 window: ~94 ms is right at S#10. If it reads ~140 ms, the OPS
  has slowed down. Stop and query the OPS **before** restarting.
  [Details](#ops-sampling-change-149-speeds)
- If TrackMan does not show a shot, the ball was outside its hit zone: that
  shot has nothing to compare against.

### Back home

- [ ] **26. Copy everything off the Pi** (the whole `~/openflight_sessions/studio`
      folder, terminal logs, tails, GPIO logs, stills) and the phone video.
- [ ] **27. TrackMan export** through SwingSync.
- [ ] **28. Label the camera clips** in `camera_labels.csv` (shot, false,
      early, unclear, plus the impact frame), then run `latency`, `triage` and
      `compare`. [Details](#after-the-session)
- [ ] **28b. Review every false fire in the dump viewer:** the **board fire**
      chip (rule, floor, threshold, aim), the **Static scene** card, and the
      board's club points on the range map. Label the non-shot dumps
      (22c, 22e) with what moved. [Details](#after-the-session)
- [ ] **29. Publish** the session as a release.

### Firmware and software work (not needed for the session)

None of this needs the studio.

- [x] **30. IWR firmware 1.0.5** (real mount heights, which search limit
      the fit hit, the fire record) and **1.0.6** (the aim in the fire
      record, the follow lead). [Details](#firmware-106-the-aim-and-the-fire-record)
- [ ] **31. Tune the self-trigger offline** on labelled dumps (Nov 1, Robin's
      Nov 21-25, Max's and Mathijs's December range sessions, the next
      session). [Details](#improving-the-self-trigger-with-the-data-we-have)
- [ ] **32. Open issues the next session feeds:** [openflight #424](https://github.com/open-flight/openflight/issues/424) floor model, [openflight #425](https://github.com/open-flight/openflight/issues/425)
      no-ball verdict, [openflight #426](https://github.com/open-flight/openflight/issues/426) waggles, [openflight #427](https://github.com/open-flight/openflight/issues/427) near misses, [openflight #428](https://github.com/open-flight/openflight/issues/428) detector CPU,
      [openflight #429](https://github.com/open-flight/openflight/issues/429) still-return tracks, [openflight #430](https://github.com/open-flight/openflight/issues/430) Adaptive16, [openflight #432](https://github.com/open-flight/openflight/issues/432) host bugs.

### Testing with Mathijs

Mathijs tests the IWR firmware builds on his rig; the development stays here.

- **Start from the replay.** [Trigger replay 2026-11-30](reports/trigger-replay-2026-11-30/README.md)
  has the 159 labelled dumps, the scripts and what was already tried. The
  dumps are in the
  [Nov 1 release](https://github.com/HuggeK/OpenFlight-Radar-Workbench/releases/tag/studio-session-2026-11-01)
  and Robin's Nov 21-25 release; ask Robin for that link.
- **What is already settled, so it is not redone.** The rule fires at impact
  on real shots. Moving the watched bin past the ball loses real shots, so
  the offset stays at 0.2 m. Most false triggers do not reproduce, because
  the replay starts cold.
- **Why the fire record (30c) comes first.** 60 of the 73 false triggers
  cannot be replayed today. With the trigger's state saved at each fire
  (noise floor, club track points, which rule fired, tee and band bins), they
  can. It can be tested on the host through `firmware_replay` before
  flashing a board.
- **What comes back to the session.** The best settings from 31 come back
  as their own block in the next session. The "record loose" block gives
  dumps that include the shots a stricter setting would miss.
- **His rig as a second one.** Idle and waggle counts at SNR 1 and 3 on
  firmware 1.0.6, with `--debug`, so each false fire keeps its record.
- **Where the code goes.** Use a branch off `feat/iwr-self-trigger` in
  open-flight/openflight, as the working group agreed, so Cormac, Jamorro,
  Robin and Hugo see it. Bump the firmware version and quote the git hash
  in every report: two different images have both been called 1.0.3.

---

Everything below explains the steps above.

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

### Camera: check the picture

On 2026-11-18 the OpenFlight camera gave a black frame, at auto exposure and at
a fixed 200 ms. The camera clips are the ground truth for the
[offline tests](#camera-record-every-trigger-for-offline-tests), so fix it at
home:

- [ ] Power off, then check for a lens cover and reseat the ribbon cable at both
      ends.
- [ ] `rpicam-hello --list-cameras` lists the OV9281 with the 320×200 mode (the
      high-speed driver must be rebuilt after a kernel upgrade).
- [ ] Start the kiosk with the session's camera flags and save a still:
      `curl -s http://localhost:8080/api/camera/preview.jpg -o still.jpg`.
      Focus on the ball at the tee distance and lock the focus.

### OPS: clean saved settings (keep rolling-buffer mode saved, for now)

The sound trigger is gone, so the HOST_INT reason for saving rolling-buffer
mode to the OPS's flash is gone too. **But do not remove it yet:** with
`--iwr6843-self-trigger` the OPS still starts the sound-trigger way
(`prepare_persisted_rolling_buffer()` in `feat/iwr-self-trigger`), which
never sends `GC` and expects the OPS to *boot* in rolling-buffer mode. Without
the saved mode the OPS boots in normal mode and the IWR's `S!` gives no dump.

What to do instead:

- [ ] Reset the OPS's saved settings to factory defaults (the reset command
      is in OmniPreSense's API document AN-010; check it there first), then
      re-run the one-time setup and power-cycle:

      ```bash
      uv run python scripts/hardware-test/test_rolling_buffer_persist.py --setup
      # unplug the OPS for 3 s, plug it back in
      uv run python scripts/hardware-test/test_rolling_buffer_persist.py --test
      ```

      The setup saves `GC` and `S#16` but never clears the speed trigger, so
      a speed trigger left over from an `--trigger hardware` run can be saved
      with it. That is the likely cause of Robinante's "OPS fires on its own
      before the IWR's S!" (2026-11-22).
- [ ] Self-fire check: OpenFlight running with `--iwr6843-self-trigger`,
      nobody moving, 10 minutes. Any OPS dump in the OPS tail without an
      `S!` just before it is the OPS firing on its own. On 1.3.3 its UART
      trigger message says it was the speed trigger; without that message,
      check that HOST_INT (J3 pin 3) is not floating now the mic is gone
      (10 kΩ pull-down to GND).
- [ ] OPS frequency commands for the
      [interference test](#ops-and-trackman-interference-robinantes-offset-theory):
      `?F`, `T=-2`, `?F`, then check that `T=0` undoes it and whether it
      survives a power cycle. Never send `A!` here.
- Follow-up for `feat/iwr-self-trigger`, not for this session: send `GC`,
  `S#` and "speed trigger off" at startup on the `S!` path, like
  `--trigger hardware` does. Then the saved rolling-buffer mode and its
  setup script can go.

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

## Before the first shot

### Measure

![Side view: tee and net are taped from the enclosure front at antenna height; radar height is floor to antenna centre; ball height is mat plus 0.021 m](assets/issue-2/side-view.svg)

| Flag | Measure | 2026-11-01 |
| --- | --- | --- |
| `--iwr6843-tee-m` | Tape from the **enclosure front** (radar front face, at antenna height, not the bottom lip) → ball centre, horizontal. Enter the reading as it is: the software adds the antenna depth (30 mm today, 27 mm after openflight PR 1; the kiosk logs which). | 1.57 |
| `--iwr6843-net-m` | Same start point → net (not ball → net) | 5.30 |
| `--iwr6843-radar-height-m` | Floor → antenna centre. **0.0525 m without feet**, already saved in the board calibration on the Pi, so no flag. With feet or a raised mount (the validated height is ~0.15 m): pass the real height. | 0.04 (board centre) |
| `--iwr6843-ball-height-m` | Same floor → ball centre = mat + 0.021 (4 cm mat → 0.061) | 0.04 (should be 0.061) |
| `--iwr6843-tilt-deg` | Inclinometer on the IWR mount; note both readings | 10.1 (inclinometer ~9.9) |
| azimuth | Nothing to pass: the calibration file from [the can](#iwr-azimuth-re-measure-with-the-can-then-save). Keep `--iwr6843-azimuth-offset-deg 0`. | 0, never calibrated |

Measure both heights from the floor the unit stands on (lay a level across if
the mat is higher). **Write down every raw tape reading**, not only the flag
values.

### Start and check

- [ ] Start OpenFlight from the desktop icon, not over SSH (Ctrl+C must work).
- [ ] The saved calibration is loaded: the kiosk log shows
      `[IWR6843] Calibration: /home/openfl/.config/openflight/iwr6843_calibration.json`,
      and

      ```bash
      python3 -c "import json,os;d=json.load(open(os.path.expanduser('~/.config/openflight/iwr6843_calibration.json')));print(d.get('azimuth_offset_rad'), d.get('radar_height_m'))"
      ```

      prints the can's offset and 0.0525.
- [ ] Tee check with the radar: with `--iwr6843-ball-detector on`, place the
      ball. Once it is locked, the banner's range (from the antenna) should be
      the tee tape plus the logged array depth within one bin (4.7 cm). If they disagree by more
      than a bin, trust the radar and re-measure.
- [ ] `session_tools/build_info.sh studio` and `session_tools/gpio_j3_logger.sh`.
- [ ] Clock synced (`timedatectl`), battery charged above 0 °C.
- [ ] Persistent OS logs are on (`journalctl --disk-usage`; see
      [At home](#pi-logs-that-survive-a-reboot)), so kernel UART errors, NTP
      and RTC events around a sample-rate change survive a reboot.
- [ ] At least ~10 GB free (`df -h /`).
- [ ] Log the IWR's GPIO17 trigger edge next to J3 (GPIO18):
      `session_tools/gpio_j3_logger.sh 17`
- [ ] Keep the unit in **one position per block** and note any move with the
      time; on 2026-11-01 the IWR was much better on the right side than beside
      the TrackMan. Which block goes where: [Placement](#placement).
- [ ] Use `--session-location studio`, not a name that reads like TrackMan data.
- [ ] **Set the OPS buffer split to S#10:** add `--sound-pre-trigger 10` to the
      start command. Without it, `feat/iwr-self-trigger` uses S#24 whenever
      `--iwr6843-self-trigger` is on, which kept only ~42 ms of ball on
      2026-11-01 (see [OPS buffer split](#test-1-ops-buffer-split-s10-instead-of-s24)).
      Check the first capture: `trigger_offset_ms` should read **42.67**.
- [ ] Camera flags for the [offline tests](#camera-record-every-trigger-for-offline-tests),
      including `--camera-capture-post-ms 100`.
- [ ] **Run Robinante's log tails** in two extra SSH terminals for the whole
      session (forgotten on 2026-11-01). They also give every fire its cause
      (the 11-01 logs have no `cause=` lines; `triggerLog track` per #2 is
      the other way):

      ```bash
      session_tools/log_tails.sh iwr | tee ~/openflight_sessions/studio-iwr-tail.log
      session_tools/log_tails.sh ops | tee ~/openflight_sessions/studio-ops-tail.log
      ```

      Timeouts are normal. Check that it captures on a valid swing, stays
      quiet when nothing moves, and rearms (also after a timeout).
- [ ] Reference video: a phone on a tripod for the whole session. Clap at the
      start of each block and note the Pi time (`date +%T`), so the video, the
      logs and TrackMan can be lined up.
- [ ] Shakedown, one shot: OPS I/Q, IWR dump and rearm, and the camera clip
      all present.

## Placement

Two positions, as on 2026-11-01. The distance between OpenFlight and the
TrackMan does not bias the numbers: both measure the same ball from where
they stand. What matters is that each knows its own geometry (distances,
heights, tilt) and that both aim at the **same target line**, or horizontal
launch and club path carry a constant offset.

TrackMan only reports balls hit inside its configured hit zone; a ball outside it
is not recorded at all (11:49 and 11:51 on 2026-11-01). Inside the zone, ball
speed, launch, spin, club speed, smash, attack angle, club path and face came
through on every shot at both positions. Only TrackMan's extra club numbers
(face impact, low point, swing radius, D-plane tilt) came more often at L.

![Studio from above: the net downrange, TrackMan in the back wall's alcove with its hit zone in front of it, OpenFlight at L entirely to the left of the alcove and at R on the open right side, both balls inside the hit zone, each 2.00 m behind its ball on a target line to the net](assets/studio-placement.svg)

| Position | Where | TrackMan gives | 2026-11-01 |
| --- | --- | --- | --- |
| **R** | right side of the hitting area, looking downrange, open floor; ball inside TrackMan's hit zone | ball and club data; face impact and low point on 1 of 15 shots | IWR launch 0.90° MAE vs TrackMan, 1 of 10 tracks wrong |
| **L** | unit entirely to the left of TrackMan's wall alcove, its ball inside TrackMan's hit zone | ball and club data; face impact on 9 of 33, low point on 5 of 33 | 2.00° MAE, 5 of 13 tracks wrong (wall reflections and aim suspected) |

Set-up at each position, and again after every move:

- [ ] Lay an alignment stick on the target line through the ball, the same
      target TrackMan uses. Put the unit behind the ball, centred on the
      stick, pointing along it. Each 1 cm sideways off the line biases
      horizontal launch by ~0.29° at 2.00 m.
- [ ] Check that TrackMan's target is where the stick points: the target set
      in TrackMan's software, and one test shot along the stick should read
      close to 0° horizontal launch on TrackMan. Otherwise OpenFlight and
      TrackMan measure against different lines, and the difference shows up
      as a constant horizontal offset (it would look like a calibration
      error).
- [ ] Ball **2.00 m** from the unit, tape from the enclosure front
      to the ball's centre. Measure tee, net and heights as in
      [Measure](#measure).

      Why not ~1.6 m as on 2026-11-01: Robin found the OPS saturates on woods
      and driver at 6 ft (1.83 m); at 6.5 ft (1.98 m) it did not. 2.00 m is
      that distance rounded to the standard every shared capture uses. A saturated OPS clips
      its signal, which puts false peaks and a raised floor in its spectrum,
      so ball speed, club speed, spin and carry can come out wrong. The Pi's
      horizontal launch is corrected with the OPS ball speed, so a wrong speed
      also rotates horizontal launch (36-69 mph off gave 66-84° off on
      2026-11-01). The cost is a weaker echo for the IWR: about 3.9 dB less
      than at 1.6 m ((2.00/1.6)⁴ ≈ 2.4, 3.9 dB), mostly felt on wedges and chips at
      the far end of the ball's track. The branch's "ideal" band is
      1.45-1.75 m, so the ball detector's banner may not read ideal; that is
      expected here.

      Check during the session: on the first driver and wood shots, the OPS
      club and ball speed should be close to TrackMan's. If they are far off,
      note it with the shot time (that is the saturation to look for in the
      raw OPS I/Q afterwards).
- [ ] Ball detector (block 2) first: the banner should read **ideal**, with a
      range of the tee tape plus the logged array depth and a ball azimuth near 0° (with the can
      calibration saved, what is left is the unit's aim error).
- [ ] Camera reference still, with the stick and the ball in place and nobody in
      view (see [Camera](#camera-record-every-trigger-for-offline-tests)).
- [ ] At **L**: the unit stands entirely to the left of the alcove, as on
      2026-11-01, so its ball lands in TrackMan's hit zone. To cut the alcove
      wall's reflections, try it 30-50 cm further left, keep the ball inside
      the hit zone, and confirm TrackMan still reports club data before the
      block.
- [ ] Note the position letter and time in the notes for every block. Never
      compare R and L shots in one table.

| Block | Position | Why |
| --- | --- | --- |
| **First:** S#10 block for club speed and smash | **L** | TrackMan club data, the most complete at L |
| **First:** S#16 comparison block | **L**, same clubs | compared with the S#10 block at L |
| Block 0 (`swing_trigger.py` sweep) | R (or at home) | trigger only, no reference needed |
| Kiosk baseline and self-trigger tuning | R | IWR and trigger, no wall |
| IWR launch vs TrackMan | R | best IWR results, no wall |
| OPS ball speed and spin | R | from the R blocks, against TrackMan |
| IWR club path vs TrackMan | **L** (the Test 1 shots) | TrackMan's extra club numbers more often at L |
| OPS `T=-2` interference test | R and L | the test is the position difference |
| Block without `--debug` | R | trigger and rearm timing |

## Test 1: OPS buffer split (S#10 instead of S#24)

The OPS keeps 4096 samples (136.5 ms at 30 kS/s) in 32 segments of ~4.27 ms;
`S#n` is how many segments it keeps *before* the trigger. The IWR fires ~2
frames after launch and `S!` reaches the OPS in 0.17 ms, so the trigger lands
about 8 ms after impact (including the wait for the OPS's next segment). The
flag is still called `--sound-pre-trigger`, but it sets the OPS split for any
trigger that reaches the OPS as `S!`.

```mermaid
sequenceDiagram
    participant B as Club and ball
    participant I as IWR6843
    participant P as Pi (OpenFlight)
    participant O as OPS243-A
    participant C as Camera ring
    B->>I: impact (t = 0)
    Note over I: fires about 2 frames later
    I->>P: trigger notice over UART
    par at once
        P->>O: S! (J3 pin 1 rises 0.17 ms later)
    and
        P->>C: freeze: keep 150 ms before, record 50-100 ms after
    end
    Note over O: freezes on its next segment, about 8 ms after impact
    O-->>P: I/Q dump: n segments before, 32 - n after
    I-->>P: IWR dump (with --debug)
    P->>P: one shot: OPS speeds, IWR angles, camera clip
```

![Timeline around impact: OPS S#24 keeps 94 ms of club and 42 ms of ball, S#16 60 and 76 ms, S#10 35 and 102 ms; the camera keeps 142 ms before impact and 58 ms after, or 108 ms after with 100 ms post](assets/ops-buffer-split.svg)

| S#n | Before trigger | Club before impact | Ball after impact | `trigger_offset_ms` | J3 window (post-trigger) |
| --- | --- | --- | --- | --- | --- |
| 24 (branch default, 2026-11-01) | 102.4 ms | ~94 ms | ~42 ms | 102.00 | ~34 ms |
| 16 | 68.3 ms | ~60 ms | ~76 ms | 68.27 | ~68 ms |
| **10 (next session)** | 42.7 ms | ~35 ms | ~102 ms | 42.67 | ~94 ms |

Why 10: ~35 ms of club (a driver head covers ~1.5 m in that time) is enough
for club speed and the club-to-ball impact estimate, while the ball window
grows from ~42 to ~102 ms for spin and speed-curve launch estimates
([issue #355](https://github.com/open-flight/openflight/issues/355)). It also
keeps shots whose trigger fires 60-70 ms *early* (3 on 2026-11-01): their
impact still lands inside the buffer, where S#24 lost them. Indoors the ball
hits the net after ~43 ms (driver) to ~86 ms (wedge), so the gain shows most
on wedges and chips, and outdoors. The camera clips measure the ~8 ms this
rests on, shot by shot (see [Camera](#camera-record-every-trigger-for-offline-tests)).

This is the first test of the session, before Block 0, at position **L**
(TrackMan club data, see [Placement](#placement)):

- [ ] Block A, `--sound-pre-trigger 10`: 15 shots, mixed clubs (driver,
      7-iron, wedge), noting each club.
- [ ] Block B, `--sound-pre-trigger 16`: the same 15 shots with the same clubs.
- [ ] Compare **club speed and smash** against TrackMan between A and B. If
      they hold at S#10, keep S#10 for every later block and propose it as
      the self-trigger default in `feat/iwr-self-trigger`; if not, run the
      rest at S#16 and note why.
- [ ] Note any shot where the OPS `impact_offset_from_trigger_ms` is missing
      or the club phase looks cut short.

## Block 0: sweep the self-trigger without the kiosk

[`scripts/iwr6843/swing_trigger.py`](https://github.com/open-flight/openflight/blob/feat/iwr-self-trigger/scripts/iwr6843/swing_trigger.py)
in the OpenFlight checkout arms the IWR self-trigger on its own: it samples
the empty lane for 2 s (prints the floor p95 and the threshold), arms
`triggerCfg` at `--snr`, and for every fire prints the club track and
**PASS** when the club track's range impact fired. No OPS, no readback, so no
7.7 s blind window: a fast way to count what fires the trigger.

Stop the kiosk first (it owns the UART). Then, per SNR:

```bash
cd ~/openflight
uv run --no-sync python scripts/iwr6843/swing_trigger.py \
  --port /dev/serial/by-id/usb-Silicon_Labs_CP2105_Dual_USB_to_UART_Bridge_Controller_01310F8D-if00-port0 \
  --tee-m 1.57 --snr 1.5
```

| SNR | Real swings (10) | Addresses (5) | Waggles (5) | Takeaways stopped at hip (5) | Downswings stopped short of the ball (5) | Whiffs (3) | Practice swings beside the ball (5) | Walking past (1 min) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1.5 | | | | | | | | |
| 2.0 | | | | | | | | |
| 3.0 | | | | | | | | |

Note the floor p95 for each run (it says how noisy the bay is), and for every
fire its cause and whether it is PASS (club track) or FAIL (something else).
Ctrl+C prints `passed/swings`. Pick the SNR for the kiosk blocks from this
table. No camera clips here: the kiosk is stopped.

## Kiosk baseline

The kiosk with the SNR picked in Block 0 and no tuning flag, 15 shots at R. Every
self-trigger block below is compared with this one (2026-11-01: 57 of 76 real
shots on time).

## Self-trigger tuning

All need `--iwr6843-self-trigger`. One flag per block on top of the
baseline. Run them in this order; short on time, stop after block 3:

```mermaid
flowchart TD
  S0["Block 0: pick the SNR"] --> KB["Kiosk baseline at that SNR"]
  KB --> B1["Block 1: SNR 3.0"]
  B1 --> B3["Block 3: veto-no-ball on<br/>count vetoed real shots"]
  B3 --> B2["Block 2: ball detector on, then follow"]
  B2 --> Q{"False triggers left?"}
  Q -- no --> K["Keep the best settings;<br/>block without --debug"]
  Q -- yes --> B5["Block 5: SNR 1.5 vs 2.0"] --> K
  B2 -. "only with 2 or 3 on" .-> B6["Block 6: ball SNR 2"]
```

| Block | Flag | Default | Try | What to look for |
| --- | --- | --- | --- | --- |
| 1 | `--iwr6843-self-trigger-snr` | 1.5 (session) | 3.0, offset stays 0.2 m | Replaced the offset 0.4/0.6 block. In the replay ([report](reports/trigger-replay-2026-11-30/README.md)) 0.4 m kept 48 and 0.6 m 38 of 67 real shots: the club never gets past the ball in range, so the crossing rule has nothing to cross. SNR 3.0 kept 65 of 67 and dropped 5 of 13 replayable false triggers. |
| 2 | `--iwr6843-ball-detector` | off | on, then follow | `on` locks the placed ball for the onboard shot machine and drives the kiosk's "ball placed" banner; `follow` also aims the self-trigger at the locked ball. Does the banner track ball placement, and does `follow` reduce false triggers? The banner's poll holds the IWR serial port about once a second. |
| 3 | `--iwr6843-veto-no-ball` | off | on | Skips the readback and rearms at once when the firmware sees no ball flight (waggle, raking a ball over). Shortens the 7.7 s blind window after a false trigger; off by default because the firmware's ball tracker still misses real balls. Count real shots it vetoes: the camera clip of each vetoed trigger shows whether a ball left. |
| 4 | `--iwr6843-self-trigger-bin` | from `--iwr6843-tee-m` | *dropped* | In the replay, +2 bins lost 19 of 67 real shots and -2 bins fired 4-6 ms early on most. |
| 5 | `--iwr6843-self-trigger-snr` | 1 | 1.5 vs 2.0, same block length | 2.0 caught real shots and 3.0 missed them on 2026-11-01, but neither stopped false triggers. Confirm with the tails running. |
| 6 | `--iwr6843-ball-snr` | firmware's, 1 | 2 | Ball tracker threshold, separate from the trigger SNR. Only with block 2 or 3. |

For each block, at the end:

```bash
python -m openflight_bench.session triage --triggers terminal_logs/kiosk_*.log
```

and walk a few minutes around the unit without swinging, then address and
waggle without hitting, to count movement triggers.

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
  LB --> U2["impact to trigger latency<br/>behind the S#35;10 split"]
  LB --> U3["score the replays:<br/>net, LCMF, veto"]
  REF["reference still<br/>per position"] --> U4["ball position and aim:<br/>tee-m, stick, TrackMan"]
```

| Question | What to read in the clip | What it checks or tunes | Tool |
| --- | --- | --- | --- |
| Real shot, false trigger or early trigger? | Ball gone after the trigger frame, or still on the mat; club through the ball or not | Block 0 and blocks 1-6 counts; real shots that `--iwr6843-veto-no-ball` vetoed | [`camera_strip.py`](../session_tools/camera_strip.py) |
| When was impact? | First frame where the ball has moved; 450 fps is 2.2 ms per frame | The ~8 ms impact → trigger the S#10 split rests on, and its spread; early triggers | Per-frame `host_timestamp_ns` against `trigger_host_timestamp_ns` in `frames.npz`; by eye in the strip for now |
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

- [ ] Picture checked at home ([Camera: check the picture](#camera-check-the-picture)).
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

- [ ] Reference still at each position, after the set-up checklist, with the
      alignment stick on the target line, the ball on the tee and nobody in
      view:

      ```bash
      curl -s http://localhost:8080/api/camera/preview.jpg \
        -o ~/openflight_sessions/studio/ref_R_$(date +%H%M%S).jpg   # ref_L_ at L
      ```

      The still comes from the preview stream. Check once that it shows the
      same view as a clip's `trigger.pgm`.
- [ ] Note the club for every block (the clip shows the strike, not the club).

## OPS and TrackMan interference (Robinante's offset theory)

The OPS243 and TrackMan both radiate in the same room; shifting the OPS
carrier away from TrackMan's might remove interference. With OpenFlight
**stopped** (the OPS port free), on `/dev/ttyAMA0` at 230400 baud:

1. `?F` and note the frequency.
2. `T=-2` (frequency offset), wait 15 s, `?F` again.
3. Start OpenFlight, hit 10 shots at both positions (beside TrackMan and
   away from it) and compare ball and club speed with TrackMan's numbers.

Try it at home first (see [At home](#ops-clean-saved-settings-keep-rolling-buffer-mode-saved-for-now)),
and run it only after the ×1.49 sample-rate problem below is ruled out.

On 2026-11-01 the large speed errors were not interference: the OPS read
1.49 × TrackMan from 11:37:53 until a restart, in both positions (see below).
Export TrackMan through SwingSync again and run
`python -m openflight_bench.session compare` to size what is left.

## OPS sampling change (×1.49 speeds)

- [ ] Keep `gpio_j3_logger.sh` running and watch the J3 window: at S#10 and
      30 kS/s it should be ~94 ms; ~140 ms means the OPS slowed to 20 kS/s
      (×1.5, as on 2026-11-01, when S#24 went from ~34 to ~48-51 ms). The
      `S#24` → `S2` theory below means any `S#` re-arm can do this, so keep
      the check whatever the split.
- [ ] When it happens, stop OpenFlight and query the OPS before any restart:
      sample rate and module settings (`S?`, `??`; confirm the query commands
      in OmniPreSense's API document AN-010 first), and save the replies.
- [ ] Note what happened just before (here: a normal rearm at 11:37:26, the
      shot before had 83.5 mph and 1.34 % clipped samples).
- [ ] Check whether a restart alone fixes it (it did on 2026-11-01).
- [ ] Check without J3 too: every `rolling_buffer_capture` in the session
      JSONL carries the OPS's `trigger_offset_ms`. At S#10 that is 42.67 at
      30 kS/s and 64.0 at 20 kS/s (S#24 on 2026-11-01: 102.0 and 154.0).
- [ ] Read the OPS's UART error counters (`query_uart_baud()` in
      `openflight.ops243`) before and after the session.
- [ ] Note the time of the "cue" games (poking the ball to set off the
      trigger): the camera only records around a trigger, so only the log
      shows what happened between triggers.

## Other checks

- A block **without `--debug`**: the blind window should drop from 7.7 s to
  about 1 s, and `l3release refused` should disappear. No LCMF launch then.
- Quick double shots: is the IWR ready again within 2 s of the previous one?
- Practice swings away from the radar's beam, to confirm they are the cause.
- `--debug` UI request: show shot times (HH:MM:SS) in the history tab.

## Firmware 1.0.6: the aim and the fire record

**Done.** 1.0.5 shipped all three changes below. 1.0.6 adds where the trigger
aimed to the fire record: `tee`, `ball` or `fallback`, the locked ball, the
follow lead, and the time from the frame to `Triggered`. The kiosk on the
PR 421 branch asks for 1.0.6.

What to check on the first swing:

| Where | What |
| --- | --- |
| Kiosk log | `[IWR6843] Firmware 1.0.6`; the trigger aim line at startup (`unmeasured` until a range correction is set) |
| `triggerLog fire` | A `fireaim dest=... locked=... lead=... noticeus=...` line after the record |
| Dump viewer | **board fire** chip, the board's club points (diamonds), the **mount** chip with your heights from the session log |
| Setup banner | With the ball detector on: a warning if the locked ball is more than a bin off the tape |

## Firmware 1.0.5: mount heights, search-limit report, fire record

Kept for reference. Three changes, built and flashed together as 1.0.5: two
to the board's ball-direction fit and one to the self-trigger.

### (a) Real mount heights

**The bug.** The board's ball-direction fit always assumes the antenna is
0.152 m above the floor and the ball 0.04 m: the defaults in
`l3_ball_fit_cfg_defaults()` (`firmware/iwr6843/l3_ball_fit.c`, lines 60-78).
`l3_dump.c` builds the ball tracker from those defaults (around line 3500) and
no `trackCfg` sub-mode changes them. On the host,
`BoardCalibration.tunable_overrides()` (`board_calibration.py`) returns the
calibration's radar height, but only the offline replay uses it; the live kiosk
never sends it. Our mounts: antenna 0.0525 m (Hugo, recessed) and 0.057 m
(Robin), ball 0.061 m and 0.021 m.

**What it affects.** The fit draws the ball's path from the tee, whose height
it takes from these values, and scores each point against both the direct echo
and its floor reflection, mirrored about the floor at the radar height. Wrong
heights put the tee and the mirror in the wrong place, which biases the
elevation.

**What to expect.** Replaying 195 dumps (Nov 1 and Robin's Nov 21-25) with the
real heights did not change the failure counts (2026-11-29: search limit 36,
too few angles 20, geometry 7, scatter 6, launch angles 0 either way). So this
is a correctness fix, not the cure for the missing launch angles.

**The change:**

1. Firmware: a `trackCfg fitGeom <radarHeightM> <teeBallHeightM>` sub-mode,
   next to `trackCfg ballSnr`, that sets `gBallTrackCfg.fit.radarHeightM` and
   `.teeBallHeightM`. Accept down to about 0.02 m: the replay's tunable range
   starts at 0.05 m, which a 0.04 m mount would fall below.
2. Firmware: the search-limit report, see (b) below.
3. Host: send `trackCfg fitGeom` at start, next to `trackCfg cal`, from the
   calibration's `radar_height_m` (or `--iwr6843-radar-height-m`) and
   `--iwr6843-ball-height-m`; log the line.
4. Tests (failing first): the CLI parses and rejects bad values; the host
   sends the line with the measured heights; a replay with the heights set
   matches the board.

### (b) Which search limit the fit hit

"Best direction on the search limit" (grid edge) is the biggest failure group:
25 of 70 in the first replay, 36 of 70 with the board's real tilt. Today the
board only says *that* the best direction sat on a limit, not *which*, so the
cause cannot be told apart:

| Limit hit | Points to |
| --- | --- |
| VLA 60° (top) | Elevation pulled up: floor or net reflections, or a wrong speed in the motion correction |
| VLA -10° (bottom) | Elevation pulled down: the tilt or the mount height (see (a)) |
| HLA +45° or -45° | Sideways bias: wall reflections (the L position), the azimuth calibration, or aim |

1. Firmware (`l3_ball_fit.c`): when the best direction is on a limit, record
   which one (`vla_max`, `vla_min`, `hla_max`, `hla_min`, or two at a corner)
   and the angle it reached, in `l3_ball_fit_t` next to `why`.
2. Print it in `triggerLog shot` and in the result packet
   (`why=grid_edge edge=vla_max`).
3. Host: log it with the capture, and show it in the replay summary
   (`LaunchSummary.angle_why`) so old dumps can be sorted the same way.
4. Tests: a fit forced onto each limit reports that limit.
5. Then re-sort the 2026-11-01 and Robin's dumps by limit, and change the
   search box only if the data shows real launches outside it (a high wedge
   above 60°).

### (c) A fire record for the self-trigger

The trigger replay ([report](reports/trigger-replay-2026-11-30/README.md)) could re-create the board's decision on
67 of 86 real shots, but on only 13 of 73 false triggers. The dumps keep
about 18 ms before each fire and none of the trigger's state, so why most
false triggers fired cannot be seen.

1. With each fire, store the noise floor, the club track's points since it
   was acquired (range, time, Doppler, confidence), the rule that fired
   (`crossing`, `end`, `leave`) and the tee and band bins, in the dump header
   (a new dump version) and as one CLI line.
2. Host: log that line with the capture; the replay starts from the stored
   state instead of cold.
3. Tests: a replay started from a stored record fires on the same frame as
   the board.

Optional in the same release: a `trackCfg` sub-mode for the club track's
minimum confidence, so the replay's best combination (SNR 3.0, minimum
confidence 0.4) can be tried live.

### Build, flash and check

1. Build and flash: `make -C firmware build-native` (or `docker-build`), bump
   the version to 1.0.5, flash with `firmware/flash_iwr6843.py` (S1 switches as
   in the flashing guide), then check `[IWR6843] Firmware 1.0.5` and the
   `fitGeom` line in the kiosk log.
2. After the next session: count the search-limit failures by limit.

## Improving the self-trigger with the data we have

**What we have.** Every saved dump holds the frames around one fire, so the
board's trigger, club track and impact can be replayed with other settings
(`firmware_replay.py`, the tunables in `tunables.py`, the sweep in
`scripts/analysis/fit_constants.py`). Labels can come from the OPS (zero
outbound readings: no ball left), the camera clip, and TrackMan's or
Toptracer's shot times. The data: Nov 1 (124 dumps), Robin's Nov 21-25 (96),
and the next session.

**What it can and cannot show.**

- It can show *why* a fire happened (takeaway, waggle, the real club) and how
  late the fire was after impact on real shots, then test settings that would
  have rejected the false ones or fired sooner.
- It cannot show missed shots: a swing that never fired left no dump. So a
  stricter setting can be checked for the false fires it removes, but not for
  real shots it would newly miss.

**How to close that gap: record loose, tune strict.** For one block, run a
deliberately loose trigger (low SNR, offset 0) so that almost every motion
fires: real swings, practice swings, waggles, takeaways, noted in order. That
dump set contains the misses-to-be, and a stricter setting can then be scored
on both sides offline.

**Steps:**

1. Label each dump: real shot, takeaway, waggle or practice swing, unclear
   (camera, OPS outbound readings, reference time).
2. For real shots, also label the impact frame (dump viewer, annotate mode),
   so the delay from impact to fire is measured.
3. Replay the trigger and club-track settings (`trig.approachBins`,
   `trig.pastBins`, `club.*`) and score real fires kept, false fires removed
   and the delay.
4. Bring the best settings to the next session as their own block.

## Non-shots on purpose

The replay test (`tests/test_iwr6843_labelled_replay.py`) scores real shots
only: every recording in the repo is a swing that hit a ball. A setting that
fires earlier or on less can look better there and fire on a waggle at the
range. Block 22c gives the replay its first captures that must not fire.

- Run it with the kiosk's own settings, not the loose ones, so each fire is a
  false trigger the kiosk would really have made.
- Clap and note `date +%T` before each kind (practice swings, waggles, ...),
  and write down every motion in order. Most of them should leave **no** dump;
  each one that does is labelled `false` with its motion.
- Afterwards these dumps go into the repo's replay manifest as
  `expect: fires: false` (openflight PR 5). On firmware 1.0.6 each one carries
  its fire record, so the replay starts from the board's own floor instead of
  cold, and the dump viewer shows why it fired.
- **The empty room (22e)** answers a different question: how often the bay
  alone fires at SNR 1 (about 6 a minute in an empty room, [openflight #424](https://github.com/open-flight/openflight/issues/424)), and in which
  bins. The record's strongest return per bin, against the dump's clutter
  map, shows whether a per-bin floor ([openflight #424](https://github.com/open-flight/openflight/issues/424)) would have held.
- **Air swings** are what the no-ball verdict ([openflight #425](https://github.com/open-flight/openflight/issues/425)) must call practice
  swings, without ever calling a real shot one. Note each with its time.

## Distance sweep

One session per distance answers two open questions at once: where the OPS
starts to clip on fast clubs, and how far out the IWR still sees the ball.

- Same position (R), same clubs and order at each distance: 5 wedges, 5
  7-irons, 5 drivers. Change only the tee (and the tee flags).
- `--debug` on, so each shot keeps its `.l3dump`. The OPS raw I/Q is already
  saved for every shot (`rolling_buffer_capture` in the session JSONL).
- At each distance: re-tape, run the IWR range check (step 7b), and write down
  both. Note the start time of each distance.
- Afterwards: count the OPS samples at the ADC rails per capture
  ([After the session](#after-the-session)), and plot the IWR's ball track
  length against distance and club.

## Better data for the ball line search

The [ball line report](reports/ball-line-2026-11-30/README.md) found the ball
at its true speed on 55 of 86 IWR self-trigger shots (arming at the board's
own fire) and on 65 of 71 sound-triggered dumps with reviewed labels, against
9 and 25 for the board's ball tracker. What the misses need from a session:

| Miss | Shots | What to record |
| --- | --- | --- |
| The dump starts after impact: the ball is already 0.5-1.4 m out (2026-11-01) | most of Hugo's | `gpio_j3_logger.sh 17` (the IWR's fire) beside the camera clip and the phone video, so each dump's start can be set against the impact. If the sound sensor is still fitted, keep its GATE edge in the J3 log as the impact time. |
| The ball leaves the dump's range window before 5 points | Hugo's late dumps, drivers | The adaptive 47f3ms capture (keeps ~69 ms after impact), one block, if time allows |
| Slow chips: the ball never separates from the club | Robin's 23-31 m/s | The chips in block 22b; 2.00 m gives the club more room to clear |
| No angles to score the line search on | Robin's shots | TrackMan's export with **horizontal and vertical launch** for every shot (swingsync CSV), and ask Robin for his |

Afterwards: replay the block with `ReplayConfig(ball_line=BallLineTuning())`
and score speed and angles against TrackMan (`scripts/angles.py` in the
report).

## After the session

- [ ] Copy everything off the Pi before deleting anything: the whole
      `~/openflight_sessions/studio` folder (camera clips, IWR dumps, JSONL),
      `terminal_logs/`, both tails, the J3 and GPIO17 logs and the reference
      stills, plus the phone video. On 2026-11-01 the clips stayed on the Pi.
- [ ] Trigger timing: `session_tools/export_camera_triggers.py` →
      `python -m openflight_bench.session latency --camera ... --gpio ...`.
- [ ] Label every camera clip in `camera_labels.csv`
      (`capture,label,impact_frame,club,note`; label is `shot`, `false`,
      `early` or `unclear`), and the on-time IWR dumps in the dump viewer's
      annotate mode, with TrackMan as the reference.
- [ ] `triage` and, with the SwingSync export, `compare`. Give every count with
      its denominator, per block and position.
- [ ] Can calibration after the fact: replay the session's dumps with
      `azimuth_offset_rad` 0 and with the saved value, and compare both
      horizontal launches with TrackMan's
      ([details](#iwr-azimuth-re-measure-with-the-can-then-save)).
- [ ] **OPS saturation:** for every `rolling_buffer_capture`, count the I/Q
      samples at the ADC rails and where they fall against the club and ball
      times; compare club and ball speed with TrackMan on the shots that clip.
      On 2026-05-01, 37 of 41 captures hit the rails.
- [ ] **Board → `S!` → OPS delay ([openflight #388](https://github.com/open-flight/openflight/issues/388)):** from `gpio_j3_logger.sh 17`
      (the IWR's fire edge) and `gpio_j3_logger.sh` (the OPS J3 output), per
      shot, against the impact frame in the camera clip. The fire record's
      notice time (frame to `Triggered`) splits the board's share. There is
      no valid earlier figure: Robin's 27-50 ms was measured with the OPS
      trigger on.
- [ ] **Trigger timing from the tail:** grep the saved IWR tail for
      `impact fit` and list `refined-trigger` per shot, with the verdict.
- [ ] **False fires in the dump viewer:** open each one. Read the board
      fire chip (rule, floor, threshold, aim), the Static scene card (what
      stood still, and the strongest return per bin) and the club points on
      the range map. Label the non-shot dumps with what moved.
- [ ] **Label more of the range sessions:** the ball and club points of
      Max's (2026-12-03) and Mathijs's (2026-12-04) dumps, in annotate mode.
      The labelled replay test has 34 swings; the no-ball verdict ([openflight #425](https://github.com/open-flight/openflight/issues/425)) and
      the still-return fix ([openflight #429](https://github.com/open-flight/openflight/issues/429)) need more labelled real shots, and the
      non-shots, to prove they lose none.
- [ ] **Host issues to watch ([openflight #432](https://github.com/open-flight/openflight/issues/432)):** the trigger is logged as `sound`
      even when the IWR fired; note the inclinometer's tilt per block.
- [ ] **Setup notes** in the release README, as every shared capture needs:
      openflight commit and IWR firmware (from `build_info.sh`), cfg, OPS
      firmware and baud, trigger mode and flags, calibration file, tee, net,
      array depth, radar and ball height, tilt, position (L/R) per block, and
      the TrackMan export. Data is shared as CC BY 4.0: add a line saying so.
- [ ] Publish the session as a release, with the `.l3dump` files.
