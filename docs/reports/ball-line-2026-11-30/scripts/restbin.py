"""Where the tee sat: the static return left at the ball's spot after it leaves, vs the configured tee bin."""
import sys, pathlib, statistics as st, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import linec
from openflight.iwr6843 import firmware_replay as fr
res = collections.defaultdict(list)
for it in linec.items:
    raw = linec.sim.raw(it["path"])
    r = fr.replay_dump(raw, fr.ReplayConfig(tee_bin=it["trig_bin"], snr=it["snr"], **linec.sim.cal_overrides(it["src"])), lib=linec.sim.lib())
    bins = []
    for f in r.frames[-8:]:
        for t in f.targets:
            if abs(t.doppler_mps) < 1.6 and t.confidence > 0.5 and it["trig_bin"] - 8 <= t.range_bin <= it["trig_bin"] + 12:
                bins.append(t.range_bin)
    if bins:
        c = collections.Counter(round(b) for b in bins).most_common(1)[0][0]
        res[(it["src"], it["trig_bin"])].append(c)
for k, xs in sorted(res.items()):
    print(k, "watched bin", k[1], "-> most common static return in the last 8 frames: median bin", st.median(xs), "spread", sorted(collections.Counter(xs).items()))
