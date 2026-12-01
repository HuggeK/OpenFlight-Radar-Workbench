"""How often does the board's ball track follow the ball? Slope of its range over time vs the true radial speed."""
import json, math, pathlib, sys, collections, statistics as st
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "trigger-replay-2026-11-30" / "scripts"))
import dataset, sim
from openflight.iwr6843 import firmware_replay as fr
import numpy as np

def truth():
    """tag/path -> true ball speed m/s (TrackMan for Nov 1; reference for Robin's paired)."""
    t = {}
    caps = json.load(open(dataset.NOV01_CAPS))
    for c in caps:
        if c.get("tm_ball"):
            t[f"iwr6843_20261101_{c['tag']}.l3dump"] = (c["tm_ball"] / 2.23694, c.get("tm_launch") or 20.0)
    import csv
    ev = {r["raw_dump"].split("/")[-1]: r for r in csv.DictReader(open(dataset.ROB / "openflight_event_pairings.csv", encoding="utf-8-sig")) if r["raw_dump"]}
    ref = {}
    for r in csv.DictReader(open(dataset.ROB / "reference_shot_pairings.csv", encoding="utf-8-sig")):
        if r["reference_mph"] and r["reference_shot"]:
            ref[(r["date"], r["reference_shot"])] = float(r["reference_mph"])
    for name, r in ev.items():
        k = (r["date"], r["reference_shot"])
        if k in ref: t[name] = (ref[k] / 2.23694, 25.0)
    return t

def run(overrides=None, ball_tuning=None, items=None, verbose=False, **extra):
    T = truth()
    rows = []
    for it in items:
        name = pathlib.Path(it["path"]).name
        if name not in T: continue
        v, vla = T[name]; radial = v * math.cos(math.radians(vla))
        kw = dict(tee_bin=it["trig_bin"], snr=it["snr"], overrides=overrides or {}, **sim.cal_overrides(it["src"]))
        if ball_tuning is not None: kw["ball_tuning"] = ball_tuning
        kw.update(extra)
        r = fr.replay_dump(sim.raw(it["path"]), fr.ReplayConfig(**kw), lib=sim.lib())
        pts = r.ball_points
        if len(pts) >= 3:
            tt = np.array([p.timestamp_us for p in pts]) * 1e-6; rr = np.array([p.range_m for p in pts])
            slope = float(np.polyfit(tt, rr, 1)[0])
            span = rr.max() - rr.min()
        else:
            slope, span = None, 0.0
        L = r.launch
        rows.append(dict(name=name, src=it["src"], radial=radial, slope=slope, n=len(pts), span=span,
                         why=L.angle_why if L else "no launch", vla=L.vla_deg if L else None, hla=L.hla_deg if L else None, speed=L.speed_mps if L else None))
    return rows

def summary(rows, label):
    ok = [r for r in rows if r["slope"] is not None and abs(r["slope"] - r["radial"]) <= 0.2 * r["radial"]]
    print(f"== {label}: {len(rows)} shots with a true speed; ball track within 20% of the true radial speed: {len(ok)}; "
          f"median track slope / true {st.median([r['slope']/r['radial'] for r in rows if r['slope']]):.2f}; "
          f"median points {st.median([r['n'] for r in rows])}, median range covered {st.median([r['span'] for r in rows]):.2f} m; "
          f"fit {dict(collections.Counter(r['why'] for r in rows))}")

if __name__ == "__main__":
    items = [i for i in dataset.items() if i["label"] == "real"]
    rows = run(items=items)
    summary(rows, "board ball tracker, live settings")
    json.dump(rows, open(pathlib.Path(__file__).parents[1] / "data" / "ball_tracker.json", "w"), indent=1)
