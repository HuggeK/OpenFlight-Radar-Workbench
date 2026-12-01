"""Sound-triggered recordings with reviewed ball labels: board tracker vs line search vs labels."""
import sys, pathlib, json, collections, dataclasses
from openflight.iwr6843 import firmware_replay as fr, firmware_host as fw
LIB = fw.build_firmware_library()
dirs = [fr.RECORDINGS_DIR, fr.RECORDINGS_DIR / "golfer_2026-09"]
def score(pts, labels, tol=1.0):
    lab = {p["frame"]: p["range_bin"] for p in labels}
    mine = {}
    for f, b in pts: mine.setdefault(f, b)
    matched = sum(1 for f, b in mine.items() if f in lab and abs(b - lab[f]) <= tol)
    cov = matched / len(lab) if lab else 0.0
    prec = matched / len(mine) if mine else 0.0
    return cov, prec
def verdict(cov, prec, n):
    if n == 0: return "none"
    return "right" if cov >= 0.5 and prec >= 0.7 else "wrong"
res = collections.Counter(); rows = []
FORCE = "--force" in sys.argv
sys.argv = [a for a in sys.argv if a != "--force"]
tun = fr.BallLineTuning(**json.loads(sys.argv[1])) if len(sys.argv) > 1 else fr.BallLineTuning()
for d in dirs:
    for path, cfg in fr.recording_configs(d):
        lab_path = path.with_name(path.name + ".labels.json")
        if not lab_path.exists(): continue
        L = json.loads(lab_path.read_text())
        labels = L.get("ball", {}).get("points") or []
        if not L.get("reviewed") or len(labels) < 3: continue
        from openflight.iwr6843.dump import parse_dump
        meta, _ = parse_dump(path.read_bytes())
        pff = cfg.post_from_frame if cfg.post_from_frame is not None else (fr.freeze_frame(meta) if FORCE else None)
        r = fr.replay_file(path, dataclasses.replace(cfg, ball_line=tun, post_from_frame=pff), lib=LIB)
        trk = [(p.frame, p.range_bin) for p in r.ball_points]
        line = [(p.frame, p.range_bin) for p in (r.ball_line.points if r.ball_line else ())]
        tc, tp = score(trk, labels); lc, lp = score(line, labels)
        tv, lv = verdict(tc, tp, len(trk)), verdict(lc, lp, len(line))
        res[("board tracker", tv)] += 1; res[("line search", lv)] += 1
        rows.append(dict(name=path.name, labels=len(labels), tracker=tv, tcov=round(tc, 2), line=lv, lcov=round(lc, 2), lprec=round(lp, 2),
                         lwhy=r.ball_line.why if r.ball_line else "not armed", rate=round(r.ball_line.rate_mps, 1) if r.ball_line else None))
n = len(rows)
for who in ("board tracker", "line search"):
    print(f"{who:14s}: right {res[(who,'right')]}/{n}, wrong {res[(who,'wrong')]}, none {res[(who,'none')]}")
print("line misses:", collections.Counter(r["lwhy"] for r in rows if r["line"] != "right"))
json.dump(rows, open(pathlib.Path(__file__).parents[1] / "data" / "sound_triggered.json", "w"), indent=1)
