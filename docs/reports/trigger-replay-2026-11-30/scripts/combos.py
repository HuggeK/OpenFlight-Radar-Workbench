import pathlib, sys, json, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sim
base = json.load(open(str(pathlib.Path(__file__).parent.parent / "data") + "/baseline.json"))
real = [r for r in base if r["label"] == "real"]
false = [r for r in base if r["label"] != "real"]
combos = [
    ("live settings", {}),
    ("SNR 2.0", dict(snr=2.0)),
    ("club min confidence 0.4", dict(overrides={"club.minConfidence": 0.4})),
    ("SNR 2.0 + min confidence 0.4", dict(snr=2.0, overrides={"club.minConfidence": 0.4})),
    ("SNR 2.0 + min confidence 0.6", dict(snr=2.0, overrides={"club.minConfidence": 0.6})),
    ("SNR 3.0 + min confidence 0.4", dict(snr=3.0, overrides={"club.minConfidence": 0.4})),
    ("SNR 2.0 + min conf 0.4 + standing 4", dict(snr=2.0, overrides={"club.minConfidence": 0.4, "club.standingFrames": 4})),
    ("offset +2 bins (plan block 1, 0.4 m)", dict(bin_shift=2)),
    ("offset +4 bins (plan block 1, 0.6 m)", dict(bin_shift=4)),
]
out = []
for name, kw in combos:
    rf = [sim.run(r, **kw) for r in real]
    ff = [sim.run(r, **kw) for r in false]
    kept = sum(o["fired"] is not None for o in rf)
    ontime = sum(o["fired"] is not None and r["ball_frame"] is not None and abs((o["fired"] - r["ball_frame"]) * 2) <= 2 for o, r in zip(rf, real))
    base_kept = [r for r, o in zip(real, rf) if r["fired"] is not None and o["fired"] is None]
    new_real = [r for r, o in zip(real, rf) if r["fired"] is None and o["fired"] is not None]
    fired_false = sum(o["fired"] is not None for o in ff)
    new_false = sum(o["fired"] is not None and r["fired"] is None for o, r in zip(ff, false))
    out.append(dict(name=name, real_fired=kept, real_ontime=ontime, lost=len(base_kept), recovered=len(new_real), false_fired=fired_false, new_false=new_false,
                    by_src={s: (sum(o["fired"] is not None for o, r in zip(rf, real) if r["src"] == s), sum(r["src"] == s for r in real)) for s in sorted({r["src"] for r in real})}))
    print(f"{name:40s} real fired {kept}/{len(real)} (on time {ontime}, lost {len(base_kept)}, gained {len(new_real)})  false fired {fired_false}/{len(false)} (new {new_false})", flush=True)
json.dump(out, open(str(pathlib.Path(__file__).parent.parent / "data") + "/combos.json", "w"), indent=1)
