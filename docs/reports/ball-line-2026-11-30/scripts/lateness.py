"""How late the live fire (the dump's freeze) came after impact: the ball line's tee crossing vs the freeze frame."""
import sys, pathlib, math, statistics as st, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import linec
from openflight.iwr6843 import firmware_replay as fr
from openflight.iwr6843.dump import parse_dump
late = collections.defaultdict(list)
for it in linec.items:
    nm = pathlib.Path(it["path"]).name; v, vla = linec.T[nm]; radial = v*math.cos(math.radians(vla))
    raw = linec.sim.raw(it["path"]); meta, _ = parse_dump(raw)
    fz = fr.freeze_frame(meta)
    r = fr.replay_dump(raw, fr.ReplayConfig(tee_bin=it["trig_bin"], snr=it["snr"], ball_line=fr.BallLineTuning(),
                       post_from_frame=0, **linec.sim.cal_overrides(it["src"])), lib=linec.sim.lib())
    L = r.ball_line
    if not (L and L.why == "ok" and abs(L.rate_mps - radial) <= 0.2*radial): continue
    ts = {f.frame: f.timestamp_us for f in r.frames}
    # crossing of the ball's resting bin (origin) in absolute time
    p0 = L.points[0]; tee = r.ball_track.originBin; bw = p0.range_m / p0.range_bin
    cross_us = p0.timestamp_us - (p0.range_bin - tee) * bw / L.rate_mps * 1e6
    late[it["src"][:5]].append((ts[fz] - cross_us) / 1000.0)
for k, xs in late.items():
    xs.sort()
    print(f"{k}: n={len(xs)} live fire after impact, ms: median {st.median(xs):+.1f}, 10-90% {xs[len(xs)//10]:+.1f}..{xs[9*len(xs)//10]:+.1f}, all {[round(x) for x in xs]}")
