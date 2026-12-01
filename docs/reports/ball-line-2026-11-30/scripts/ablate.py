import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import angles as A
from openflight.iwr6843 import firmware_replay as fr
import io, contextlib
VAR = [
    ("defaults (all rules)", fr.BallLineTuning()),
    ("fix 1 off: min speed 5 m/s", fr.BallLineTuning(min_speed_mps=5.0)),
    ("fix 2 off: no Doppler agreement", fr.BallLineTuning(doppler_tol_mps=9.0)),
    ("fix 3 off: no club-reach rule", fr.BallLineTuning(reach_bins=0.0)),
    ("tee window 10 ms (not 40)", fr.BallLineTuning(before_ms=10.0)),
    ("min confidence 0.3", fr.BallLineTuning(min_confidence=0.3)),
    ("gate 0.7 bins", fr.BallLineTuning(gate_bins=0.7)),
]
import math
for name, tun in VAR:
    rows = A.__dict__["run2"](tun) if "run2" in A.__dict__ else None
    found = [r for r in rows if r["rate"]]
    ok = [r for r in found if abs(r["rate"] - r["radial"]) <= 0.2 * r["radial"]]
    print(f"\n## {name}: found {len(found)}, right speed {len(ok)}, wrong {len(found)-len(ok)}")
    A.compare(rows, name)
