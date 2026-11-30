"""The C line search in the replay: tracks vs the true speed, and angles vs TrackMan (Nov 1)."""
import sys, pathlib, math, json, collections, statistics as st, csv
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "trigger-replay-2026-11-30" / "scripts"))
import dataset, sim, balltrack as bt
from openflight.iwr6843 import firmware_replay as fr
T = bt.truth()
items = [i for i in dataset.items() if i["label"] == "real" and pathlib.Path(i["path"]).name in T]

def run(tuning=fr.BallLineTuning(), extra=None):
    rows = []
    for it in items:
        nm = pathlib.Path(it["path"]).name; v, vla = T[nm]; radial = v * math.cos(math.radians(vla))
        kw = dict(tee_bin=it["trig_bin"], snr=it["snr"], ball_line=tuning, **sim.cal_overrides(it["src"]))
        kw.update(extra or {})
        r = fr.replay_dump(sim.raw(it["path"]), fr.ReplayConfig(**kw), lib=sim.lib())
        L = r.ball_line
        rows.append(dict(name=nm, src=it["src"], radial=radial, v=v, fired=r.fired_frame is not None,
                         why=L.why if L else "not armed", rate=L.rate_mps if L else None, n=len(L.points) if L else 0,
                         hla=L.hla_deg if L else None, vla=L.vla_deg if L else None, fit=L.fit_why if L else "none",
                         edge=L.fit_edge if L else "none", angles=L.angles if L else 0, acc=L.fit_accepted if L else 0,
                         board_why=r.launch.angle_why if r.launch else "no launch"))
    return rows

def report(rows, label):
    found = [r for r in rows if r["rate"]]
    ok = [r for r in found if abs(r["rate"] - r["radial"]) <= 0.2 * r["radial"]]
    print(f"== {label}: line found {len(found)}/86, right speed {len(ok)} {dict(collections.Counter(r['src'][:5] for r in ok))}, wrong {len(found)-len(ok)}; "
          f"fit {dict(collections.Counter(r['fit'] for r in found))}; edges {dict(collections.Counter(r['edge'] for r in found if r['edge']!='none'))}; "
          f"median angles/points {st.median([r['angles'] for r in found]) if found else 0}/{st.median([r['n'] for r in found]) if found else 0}")

if __name__ == "__main__":
    rows = run(); report(rows, "C line search, defaults")
    json.dump(rows, open(pathlib.Path(__file__).parents[1] / "data" / "line_search.json", "w"), indent=1)
