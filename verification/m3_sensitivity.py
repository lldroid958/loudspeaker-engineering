"""Offline bend resistance and outlet loading sensitivity for the five M3 folds."""
import json
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m3_compare as model
import m3_folded as folded
import m3_plenum as plenum

DESIGN = "designs/reference-monitor-01/m3-sensitivity.json"


def fixture():
    config = folded.fixture()
    config["sensitivity"] = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    return config


def dependencies():
    return dict(folded.dependencies(), folded_sha256=m1.digest(Path(folded.__file__).read_bytes()))


def metadata(config):
    info = folded.metadata(config)
    info["source_ids"].append(DESIGN)
    info.update(solver="complex duct cascade and independent RK4 with distributed bend resistance",
                boundary="compact plenum, equivalent circular outlet load, common far-field monopole",
                uncertainty="assumed sensitivity levels, physical bend losses and outlet impedance unknown",
                validity="20–120 Hz, ka ≤ 0.25, linear plane waves, no mutual radiation")
    return info


def scenarios(config, base):
    straight, _ = plenum.layouts(base)["fixed_length"]
    curved, _ = folded.fold(base, config["design"])
    sensitivity = config["sensitivity"]
    for name, load in sensitivity["outlet_loads"].items():
        yield name, "straight", dict(straight, **load)
        for loss in sensitivity["bend_resistance"]:
            yield name, f"folded_{loss}", dict(curved, **load, bend_resistance=loss)


def delay_check(cfg, driver, rows, checks):
    # Compare the grid derivative with a finer phase difference around 33 Hz.
    index = cfg["grid_hz"].index(33)
    delays = [rows[index]["delay_s"]]
    for step in (0.025, 0.0025):
        omega = math.tau*np.array([33-step, 33+step])
        p = model.response(cfg, driver, omega, plenum.LINE, 512, True)["pressure_pa"]
        delays.append(float(-np.angle(p[1]/p[0])/(2*math.tau*step)))
    error = abs(delays[1] - delays[2])
    checks.append(dict(check="33 Hz delay refinement", delay_s=delays, error_s=error))
    if not all(map(math.isfinite, delays)) or error > 1e-6 or abs(delays[0]-delays[2]) > 0.0001:
        raise ValueError("Unconverged group delay")
    return delays[-1]


def solve(config, history):
    if config != fixture():
        raise ValueError("Missing or altered sensitivity inputs")
    cases = {}
    for name, base in config["cases"].items():
        cases[name] = {}
        for outlet, variant, cfg in scenarios(config, base):
            checks = []
            history.append(dict(case=name, outlet=outlet, variant=variant, checks=checks))
            result = model.solve(cfg, checks, (plenum.LINE,))
            rows = result["loads"][plenum.LINE]
            point = rows[cfg["grid_hz"].index(33)]
            delay = delay_check(cfg, result["imported"]["si"], rows, checks)
            cases[name].setdefault(outlet, {})[variant] = dict(
                acoustics=cfg, rows=rows, spl_33_db=20*math.log10(point["max_pa"]/20e-6),
                delay_33_ms=1000*delay, voltage_33_v=point["max_v_rms"], limit_33=point["limit"])
    return dict(imported=dict(warnings=[]), reference=model.REFERENCE, cases=cases, convergence=history)


def validate_result(config, result):
    if result["reference"] != model.REFERENCE or result["cases"].keys() != config["cases"].keys():
        raise ValueError("Invalid cached comparison")
    for name, base in config["cases"].items():
        saved = result["cases"][name]
        for outlet, variant, cfg in scenarios(config, base):
            data = saved[outlet][variant]
            if data["acoustics"] != cfg or [r["hz"] for r in data["rows"]] != cfg["grid_hz"]:
                raise ValueError("Invalid cached scenario or grid")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-sensitivity"), fixture(), sys.modules[__name__]))
