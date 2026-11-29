"""Labelled IWR trigger dataset: Hugo's 2026-11-01 studio session and Robin's Nov 21-25 release.

label:
  real   - a ball was struck and this capture is that strike
  early  - the IWR fired on a real swing before impact (ball still on the mat / shot lost)
  noball - the IWR fired with no strike at all (address, waggle, practice swing, walking)
"""
import csv, json, os, pathlib, re

S = pathlib.Path(os.environ.get("TRIGSIM_DATA", "."))  # folder holding nov01/x and robrel_zip/x (the two releases, unpacked)
NOV01_DUMPS = S / "nov01/x/OpenFlight-2026-11-01-studio/raw/iwr6843"
NOV01_CAPS = pathlib.Path(__file__).resolve().parents[3] / "reports/studio-session-2026-11-01/data/captures_20261101.json"
ROB = S / "robrel_zip/x"

NOV01_SNR = {"111546": 1.5, "113221": 1.5, "123514": 2.0, "124549": 3.0}  # filled below from logs


def nov01_snr():
    snr = {}
    for log in (S / "nov01/x/OpenFlight-2026-11-01-studio").rglob("kiosk_*.log"):
        m = re.search(r"kiosk_\d+_(\d{6})\.log", log.name)
        t = re.search(r"triggerCfg (\d+) ([0-9.]+) 1", log.read_text(errors="ignore"))
        if m and t:
            snr[m.group(1)] = (int(t.group(1)), float(t.group(2)))
    return snr


def items():
    out = []
    snr_by_kiosk = nov01_snr()
    caps = json.load(open(NOV01_CAPS))
    cat = {
        "real shot, captured": "real", "real shot, speed x1.49": "real",
        "real shot, wrong OPS speed": "real", "real shot, OPS saw no ball": "real",
        "early trigger, real shot lost": "early", "no-ball trigger": "noball", "false shot": "noball",
    }
    for c in caps:
        p = NOV01_DUMPS / f"iwr6843_20261101_{c['tag']}.l3dump"
        if not p.exists():
            continue
        run = c["run"]
        kiosk = min(snr_by_kiosk, key=lambda k: abs(int(k) - int(run)))
        trig_bin, snr = snr_by_kiosk[kiosk]
        out.append(dict(src="hugo-1101", path=str(p), label=cat[c["category"]], trig_bin=trig_bin,
                        snr=snr, club=c.get("tm_club"), note=c["category"]))
    # Robin: only camera-verified or individually paired events
    rows = list(csv.DictReader(open(ROB / "openflight_event_pairings.csv", encoding="utf-8-sig")))
    for r in rows:
        if not r["raw_dump"]:
            continue
        obs = (r["audit_observation"] or "") + " " + (r["notes"] or "")
        if "Ball leaves" in obs or (r["date"] == "2026-11-22" and r["decision"] == "accepted" and r["association"] == "paired"):
            label = "real"
        elif "Ball stays on mat" in obs or "Ball on mat" in obs:
            label = "early"
        else:
            continue
        p = ROB / r["date"].replace("2026-11-21", "2026-11-21_TrackMan").replace("2026-11-22", "2026-11-22_Toptracer").replace("2026-11-25", "2026-11-25_TrackMan")
        name = r["raw_dump"].split("/")[-1]
        hits = list(p.rglob(name))
        if not hits:
            continue
        if r["date"] == "2026-11-25":
            trig_bin = 48 if r["run"] == "172144" else 42
        elif r["date"] == "2026-11-22":
            trig_bin = 48
        else:
            trig_bin = 42
        snr = 2.0 if r["run"] == "161131" else 1.5
        out.append(dict(src="robin-" + r["date"][5:], path=str(hits[0]), label=label, trig_bin=trig_bin, snr=snr,
                        club=None, note=obs.strip()[:40]))
    return out


if __name__ == "__main__":
    import collections
    its = items()
    print(len(its)); print(collections.Counter((i["src"], i["label"]) for i in its))
    print(collections.Counter((i["src"], i["trig_bin"], i["snr"]) for i in its))
