"""Replay the labelled dumps through the board's trigger/club/impact code with chosen settings."""
import ctypes, re, sys, json, pathlib
from functools import lru_cache
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import dataset
from openflight.iwr6843 import firmware_host as fw
from openflight.iwr6843.firmware_replay import ReplayConfig, replay_dump
from openflight.iwr6843.board_calibration import BoardCalibration

ROB_CAL = dataset.ROB / "2026-11-25_TrackMan/OpenFlight/trackman-20261125-165527-8pww/iwr6843_calibration_20261121_AZIMUTH_PROVISIONAL.json"


class LibProxy:
    """The firmware library with the range-impact defaults overridden (not a replay tunable)."""
    def __init__(self, lib, impact=None):
        self._lib, self._impact = lib, impact or {}
    def __getattr__(self, name):
        attr = getattr(self._lib, name)
        if name == "l3_impact_cfg_defaults" and self._impact:
            def wrapped(ref):
                r = attr(ref)
                obj = ref._obj
                for k, v in self._impact.items():
                    setattr(obj, k, v)
                return r
            return wrapped
        return attr


@lru_cache(maxsize=None)
def cal_overrides(src):
    path = "config/iwr6843_calibration_reference.json" if src.startswith("hugo") else str(ROB_CAL)
    return BoardCalibration.from_file(path).replay_overrides()


_LIB = None
def lib():
    global _LIB
    if _LIB is None:
        _LIB = fw.build_firmware_library()
    return _LIB


@lru_cache(maxsize=None)
def raw(path):
    return pathlib.Path(path).read_bytes()


def run(item, *, bin_shift=0, snr=None, overrides=None, impact=None):
    cfg = ReplayConfig(tee_bin=item["trig_bin"] + bin_shift, snr=snr if snr is not None else item["snr"],
                       overrides=overrides or {}, **cal_overrides(item["src"]))
    r = replay_dump(raw(item["path"]), cfg, lib=LibProxy(lib(), impact))
    cause = re.search(r"cause=(\w+)", r.impact_status)
    ball0 = r.ball_points[0].frame if r.ball_points else None
    return dict(fired=r.fired_frame, cause=cause.group(1) if cause else None, ball_frame=ball0,
                ball_confirmed=" confirmed=1" in r.ball_status, n_club=len(r.points))
