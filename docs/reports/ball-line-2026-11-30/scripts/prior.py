import sys, pathlib, math, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import linec, improve
from openflight.iwr6843 import firmware_replay as fr
from openflight.iwr6843.dump import parse_dump
def run(make_tuning, label, live=True, ball_snr=None, combine=False):
    res = collections.Counter()
    for it in linec.items:
        nm = pathlib.Path(it["path"]).name; v, vla = linec.T[nm]; radial = v*math.cos(math.radians(vla))
        raw = linec.sim.raw(it["path"]); meta, _ = parse_dump(raw)
        kw = dict(tee_bin=it["trig_bin"], snr=it["snr"], ball_line=make_tuning(radial), **linec.sim.cal_overrides(it["src"]))
        if ball_snr: kw["ball_snr"] = ball_snr
        if live: kw["post_from_frame"] = fr.freeze_frame(meta)
        r = fr.replay_dump(raw, fr.ReplayConfig(**kw), lib=linec.sim.lib())
        if combine and (r.ball_line is None or r.ball_line.why != "ok"):
            kw.pop("post_from_frame", None)
            r = fr.replay_dump(raw, fr.ReplayConfig(**kw), lib=linec.sim.lib())
        L = r.ball_line
        ok = bool(L and L.why == "ok" and abs(L.rate_mps - radial) <= 0.2*radial)
        wrong = bool(L and L.why == "ok" and not ok)
        res[(it["src"][:5], "right" if ok else "wrong" if wrong else "none")] += 1
    improve.show(label, res)
B = fr.BallLineTuning
run(lambda rad: B(), "live fire (baseline)")
run(lambda rad: B(), "live fire, else replay fire", combine=True)
run(lambda rad: B(min_speed_mps=0.85*rad, max_speed_mps=1.15*rad), "speed prior ±15% (a good OPS speed)")
run(lambda rad: B(min_speed_mps=0.85*rad, max_speed_mps=1.15*rad, min_points=4, reach_bins=6.0), "speed prior + min pts 4 + reach 6")
run(lambda rad: B(), "ball snr 0.8", ball_snr=0.8)
run(lambda rad: B(min_speed_mps=0.85*rad, max_speed_mps=1.15*rad, min_points=4, reach_bins=6.0), "speed prior + pts 4 + reach 6 + snr 0.8", ball_snr=0.8)
