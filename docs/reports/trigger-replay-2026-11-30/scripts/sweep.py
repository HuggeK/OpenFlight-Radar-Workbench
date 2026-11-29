import pathlib, sys, json, time, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sim
base = json.load(open(str(pathlib.Path(__file__).parent.parent / "data") + "/baseline.json"))
real = [r for r in base if r["label"] == "real" and r["fired"] is not None and r["ball_frame"] is not None]
false = [r for r in base if r["label"] != "real" and r["fired"] is not None]
CONFIGS = [("live settings", {})]
for s in (-2, 2, 4, 6): CONFIGS.append((f"watched bin {s:+d} (≈{s*4.7:+.0f} cm)", dict(bin_shift=s)))
for v in (1.0, 2.0, 3.0, 4.0): CONFIGS.append((f"SNR {v} for all", dict(snr=v)))
for v in (6, 8, 16, 20): CONFIGS.append((f"approach bins {v} (default 12)", dict(overrides={"trig.approachBins": v})))
for v in (1, 5, 8): CONFIGS.append((f"past bins {v} (default 3)", dict(overrides={"trig.pastBins": v})))
for v in (25.0, 30.0, 35.0): CONFIGS.append((f"end rule min speed {v:.0f} m/s (default 20)", dict(impact={"endMinMps": v})))
CONFIGS.append(("end rule off (endM 0)", dict(impact={"endM": 0.0})))
for v in (0.4, 0.6): CONFIGS.append((f"club min confidence {v}", dict(overrides={"club.minConfidence": v})))
for v in (2.0, 3.0): CONFIGS.append((f"club acquire min Doppler {v} m/s", dict(overrides={"club.minAcquireDopplerMps": v})))
for v in (2, 4): CONFIGS.append((f"club standing frames {v}", dict(overrides={"club.standingFrames": v})))
only = sys.argv[1:] 
rows = []
t0 = time.time()
for name, kw in CONFIGS:
    if only and not any(o in name for o in only): continue
    kept = ontime = 0; lags = []
    for r in real:
        o = sim.run(r, **kw)
        if o["fired"] is not None:
            kept += 1; lag = (o["fired"] - r["ball_frame"]) * 2; lags.append(lag)
            ontime += abs(lag) <= 2
    ff = sum(sim.run(r, **kw)["fired"] is not None for r in false)
    rows.append((name, kept, ontime, ff, collections.Counter(lags).most_common(3)))
    print(f"{name:44s} real fired {kept:2d}/{len(real)}  within ±2 ms {ontime:2d}  false fired {ff:2d}/{len(false)}  lags {collections.Counter(lags).most_common(3)}  [{time.time()-t0:.0f}s]", flush=True)
json.dump(rows, open(str(pathlib.Path(__file__).parent.parent / "data") + "/sweep1.json", "w"))
