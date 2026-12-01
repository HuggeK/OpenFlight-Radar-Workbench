import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "trigger-replay-2026-11-30" / "scripts"))
import dataset, sim, balltrack as bt
from openflight.iwr6843 import firmware_replay as fr
T = bt.truth()
items = [i for i in dataset.items() if i["label"] == "real" and pathlib.Path(i["path"]).name in T]
sel=[i for i in items if any(k in i["path"] for k in sys.argv[1].split(","))]
for it in sel:
    name = pathlib.Path(it["path"]).name; v, vla = T[name]; radial = v*math.cos(math.radians(vla))
    r = fr.replay_dump(sim.raw(it["path"]), fr.ReplayConfig(tee_bin=it["trig_bin"], snr=it["snr"], **sim.cal_overrides(it["src"])), lib=sim.lib())
    bp = r.ball_points
    bw = bp[0].range_m / bp[0].range_bin if bp else 0.0
    print(f"\n### {name} true {v:.1f} m/s radial {radial:.1f} m/s = {radial/bw*0.002 if bw else 0:.1f} bins/2ms; fired {r.fired_frame} bw {bw:.4f}")
    t0 = bp[0] if bp else None
    for f in r.frames:
        if r.fired_frame is None or f.frame < r.fired_frame - int(sys.argv[3] if len(sys.argv)>3 else 1): continue
        exp = (t0.range_bin + radial*(f.timestamp_us - t0.timestamp_us)*1e-6/bw) if t0 else float('nan')
        tg = " ".join(f"{t.range_bin:.1f}/{t.doppler_mps:+.1f}/{t.confidence:.2f}" for t in f.targets)
        print(f"f{f.frame:2d} ball={f.ball_bin if f.ball_bin is None else round(f.ball_bin,1)!s:>6} {f.ball_why:12s} track={f.track_why:10s} exp={exp:5.1f} | {tg}")
