import sys, pathlib, math, collections, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import linec
from openflight.iwr6843 import firmware_replay as fr
from openflight.iwr6843.dump import parse_dump
def run(tuning, live_fire=False, only=None):
    res = collections.Counter(); per = {}
    for it in linec.items:
        nm = pathlib.Path(it["path"]).name
        if only and nm not in only: continue
        v, vla = linec.T[nm]; radial = v*math.cos(math.radians(vla))
        raw = linec.sim.raw(it["path"]); meta, _ = parse_dump(raw)
        kw = dict(tee_bin=it["trig_bin"], snr=it["snr"], ball_line=tuning, **linec.sim.cal_overrides(it["src"]))
        if live_fire: kw["post_from_frame"] = fr.freeze_frame(meta)
        r = fr.replay_dump(raw, fr.ReplayConfig(**kw), lib=linec.sim.lib())
        L = r.ball_line
        ok = bool(L and L.why == "ok" and abs(L.rate_mps - radial) <= 0.2*radial)
        wrong = bool(L and L.why == "ok" and not ok)
        res[(it["src"][:5], "right" if ok else "wrong" if wrong else "none")] += 1
        per[nm] = "right" if ok else "wrong" if wrong else "none"
    return res, per
def show(label, res):
    t = lambda s, c: res.get((s, c), 0)
    print(f"{label:52s} Hugo right {t('hugo-','right'):2d} wrong {t('hugo-','wrong')} | Robin right {t('robin','right'):2d} wrong {t('robin','wrong')} | total right {t('hugo-','right')+t('robin','right')} wrong {t('hugo-','wrong')+t('robin','wrong')}")
if __name__ == "__main__":
    B = fr.BallLineTuning
    for label, tun, live in [
        ("defaults, armed at the replay's fire", B(), False),
        ("defaults, armed at the live fire (dump freeze)", B(), True),
        ("live fire + min points 4", B(min_points=4), True),
        ("live fire + reach 8 bins", B(reach_bins=8.0), True),
        ("live fire + gate 1.5 bins", B(gate_bins=1.5), True),
        ("live fire + Doppler tol 2.5", B(doppler_tol_mps=2.5), True),
        ("live fire + min conf 0", B(min_confidence=0.0), True),
        ("live fire + pair gap 6", B(max_pair_frames=6), True),
    ]:
        res, per = run(tun, live); show(label, res)
