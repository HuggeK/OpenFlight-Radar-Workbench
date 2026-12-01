"""Line-search angles vs TrackMan on 2026-11-01 (HLA and VLA), by position."""
import sys, pathlib, json, csv, math, statistics as st, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import linec
from openflight.iwr6843 import firmware_replay as fr
D = pathlib.Path(__file__).parents[2] / "studio-session-2026-11-01" / "data"
tm = [r for r in csv.DictReader(open(D / "swingsync-2026-11-01.csv", encoding="utf-8-sig"))][1:]
def num(x):
    x = x.strip()
    if not x: return None
    sgn = -1 if x.endswith("L") else 1
    return sgn * float(x.rstrip("LR ").strip())
caps = {f"iwr6843_20261101_{c['tag']}.l3dump": c for c in json.load(open(linec.dataset.NOV01_CAPS)) if c.get("tm_ball")}
def tm_for(c):
    best = None
    for r in tm:
        b = float(r["Ball speed"]) / 1.609344; v = float(r["Vertical Launch angle"])
        d = abs(b - c["tm_ball"]) + abs(v - (c["tm_launch"] or 0))
        if best is None or d < best[0]: best = (d, r)
    return best[1] if best and best[0] < 0.6 else None

def compare(rows, label, use_raw=True):
    out = collections.defaultdict(list)
    for r in rows:
        if r["src"] != "hugo-1101" or r["name"] not in caps: continue
        c = caps[r["name"]]; t = tm_for(c)
        if t is None: continue
        pos = "L" if c["time"] >= "11:52" else "R"
        hla = r.get("fhla") if use_raw else r["hla"]; vla = r.get("fvla") if use_raw else r["vla"]
        if hla is None: continue
        right = r["rate"] and abs(r["rate"] - r["radial"]) <= 0.2 * r["radial"]
        out[pos].append((hla - num(t["Horizontal Launch Angle"]), vla - float(t["Vertical Launch angle"]), right, r["fit"], r.get("hs"), r.get("vs")))
    print(f"-- {label}")
    for pos in ("R", "L"):
        xs = [x for x in out[pos] if x[2]]
        if not xs: print(f"   {pos}: none"); continue
        dh = [x[0] for x in xs]; dv = [x[1] for x in xs]
        print(f"   {pos}: n={len(xs)} (right-speed lines)  HLA err mean {st.mean(dh):+.1f} sd {st.pstdev(dh):.1f} MAE {st.mean(map(abs,dh)):.1f} | VLA err mean {st.mean(dv):+.1f} sd {st.pstdev(dv):.1f} MAE {st.mean(map(abs,dv)):.1f} | "
              f"median sigma h/v {st.median([x[4] for x in xs]):.1f}/{st.median([x[5] for x in xs]):.1f} | fit {dict(collections.Counter(x[3] for x in xs))}")
    return out

def run(tuning=fr.BallLineTuning(), extra=None):
    rows = linec.run(tuning, extra)
    return rows

def run2(tuning=fr.BallLineTuning(), extra=None):
    rows = []
    for it in linec.items:
        nm = pathlib.Path(it["path"]).name; v, vla = linec.T[nm]; radial = v * math.cos(math.radians(vla))
        kw = dict(tee_bin=it["trig_bin"], snr=it["snr"], ball_line=tuning, **linec.sim.cal_overrides(it["src"])); kw.update(extra or {})
        r = fr.replay_dump(linec.sim.raw(it["path"]), fr.ReplayConfig(**kw), lib=linec.sim.lib())
        L = r.ball_line
        rows.append(dict(name=nm, src=it["src"], radial=radial, rate=L.rate_mps if L else None, fit=L.fit_why if L else "none",
                         hla=L.hla_deg if L else None, vla=L.vla_deg if L else None, fhla=L.fit_hla_deg if L else None,
                         fvla=L.fit_vla_deg if L else None, hs=L.hla_sigma_deg if L else None, vs=L.vla_sigma_deg if L else None,
                         angles=L.angles if L else 0, n=len(L.points) if L else 0, edge=L.fit_edge if L else "none"))
    return rows

if __name__ == "__main__":
    rows = run2()
    compare(rows, "line search, fit's best direction (trusted or not)")
    json.dump(rows, open(pathlib.Path(__file__).parents[1] / "data" / "angles.json", "w"), indent=1)
