import sys, pathlib, math, collections, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import linec
from openflight.iwr6843 import firmware_replay as fr
from openflight.iwr6843.dump import parse_dump
out = collections.Counter(); rows = []
for it in linec.items:
    nm = pathlib.Path(it["path"]).name; v, vla = linec.T[nm]; radial = v*math.cos(math.radians(vla))
    raw = linec.sim.raw(it["path"]); meta, _ = parse_dump(raw)
    r = fr.replay_dump(raw, fr.ReplayConfig(tee_bin=it["trig_bin"], snr=it["snr"], ball_line=fr.BallLineTuning(), **linec.sim.cal_overrides(it["src"])), lib=linec.sim.lib())
    L = r.ball_line
    if r.fired_frame is None: cat = "replay never fired (ball search not armed)"
    elif L is None: cat = "not armed"
    elif L.why != "ok": cat = f"no line ({L.why})"
    elif abs(L.rate_mps - radial) > 0.2*radial: cat = "wrong line"
    else: cat = "right"
    out[(it["src"][:5], cat)] += 1
    rows.append(dict(name=nm, src=it["src"], cat=cat, v=v, radial=radial, rate=L.rate_mps if L else None, fired=r.fired_frame,
                     freeze=fr.freeze_frame(meta) if hasattr(fr, "freeze_frame") else None, nframes=meta["n_frames"]))
for k, n in sorted(out.items()): print(k, n)
json.dump(rows, open(pathlib.Path(__file__).parents[1] / "data" / "misses.json", "w"), indent=1)
for r in rows:
    if r["cat"] != "right": print(f"{r['name'][9:28]} {r['src']:12s} {r['cat']:44s} true {r['v']:5.1f} m/s line {r['rate'] if r['rate'] is None else round(r['rate'],1)} fired {r['fired']} freeze {r['freeze']}")
