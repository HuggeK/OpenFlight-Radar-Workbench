"""Line search as a veto: does a ball line appear after false triggers?"""
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "trigger-replay-2026-11-30" / "scripts"))
import dataset, sim
from openflight.iwr6843 import firmware_replay as fr
from openflight.iwr6843.dump import parse_dump
c = collections.Counter()
for it in dataset.items():
    raw = sim.raw(it["path"]); meta, _ = parse_dump(raw)
    r = fr.replay_dump(raw, fr.ReplayConfig(tee_bin=it["trig_bin"], snr=it["snr"], ball_line=fr.BallLineTuning(),
                       post_from_frame=fr.freeze_frame(meta), **sim.cal_overrides(it["src"])), lib=sim.lib())
    L = r.ball_line
    c[(it["label"], "ball line" if L and L.why == "ok" else "no line")] += 1
for k in sorted(c): print(k, c[k])
