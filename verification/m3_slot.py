"""Offline matched rectangular and equivalent circular folded-line outlets."""
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m3_compare as model
import m3_sensitivity as sensitivity


def dependencies():
    return dict(sensitivity.dependencies(), sensitivity_sha256=m1.digest(Path(sensitivity.__file__).read_bytes()))


def metadata(config):
    info = sensitivity.metadata(config)
    info.update(boundary="baffled rectangular Rayleigh load or half-space circular approximation",
                validity="20–120 Hz, uniform slot velocity, k times diagonal ≤ 1, circular ka ≤ 0.25",
                quadrature="Gauss 8/16/32, 16 exponential terms, independent polar Gauss 64")
    return info


def variants(config, base):
    for outlet, variant, cfg in sensitivity.scenarios(config, base):
        if outlet != "half_space" or variant == "straight":
            continue
        width = cfg["bends"][0]["width_m"]
        slot = dict(cfg, slot_width_m=width, radiation_factor=0, end_correction_radii=0)
        yield variant, {"circle": cfg, "slot": slot}


def radiation_checks(cfg, checks):
    grid = cfg["grid_hz"]
    omega = math.tau*np.array(grid)
    loads = {n: model.slot_impedance(cfg, omega, n) for n in (8, 16, 32)}
    reference = model.slot_impedance(cfg, omega, 64, polar=True)
    for label, a, b, limit in [
        ("slot 8 to 16", loads[8], loads[16], 0.001),
        ("slot 16 to 32", loads[16], loads[32], 1e-6),
        ("slot polar", loads[32], reference, 1e-9),
    ]:
        model.compare({"impedance": a}, {"impedance": b}, grid, checks, label, limit)
    if np.any(loads[32].real < 0):
        raise ValueError("Active radiation load")


def solve(config, history):
    if config != sensitivity.fixture():
        raise ValueError("Missing or altered folded-line inputs")
    cases = {}
    for name, base in config["cases"].items():
        cases[name] = {}
        radiation = []
        history.append(dict(case=name, radiation=radiation))
        for variant, pair in variants(config, base):
            if not radiation:
                radiation_checks(pair["slot"], radiation)
            cases[name][variant] = {}
            for shape, cfg in pair.items():
                checks = []
                history.append(dict(case=name, variant=variant, shape=shape, checks=checks))
                result = model.solve(cfg, checks, ("tapered_line",))
                driver = result["imported"]["si"]
                rows = result["loads"]["tapered_line"]
                delay = sensitivity.delay_check(cfg, driver, rows, checks)
                omega = math.tau*np.array(cfg["grid_hz"])
                for row, z in zip(rows, model.outlet_impedance(cfg, omega)):
                    scale = row["max_v_rms"]/driver["drive"]
                    row["limited_outlet_m_s"] = scale*row["secondary_m3_s"]/cfg["outlet_m2"]
                    row["outlet_pa_s_m3"] = complex(z)
                point = rows[cfg["grid_hz"].index(33)]
                cases[name][variant][shape] = dict(
                    acoustics=cfg, rows=rows, spl_33_db=20*math.log10(point["max_pa"]/20e-6),
                    delay_33_ms=1000*delay, velocity_33_m_s=abs(point["limited_outlet_m_s"]),
                    voltage_33_v=point["max_v_rms"], limit_33=point["limit"])
    return dict(imported=dict(warnings=[]), reference=model.REFERENCE, cases=cases, convergence=history)


def validate_result(config, result):
    if result["reference"] != model.REFERENCE or result["cases"].keys() != config["cases"].keys():
        raise ValueError("Invalid cached comparison")
    for name, base in config["cases"].items():
        expected = dict(variants(config, base))
        saved = result["cases"][name]
        if saved.keys() != expected.keys():
            raise ValueError("Missing bend scenario")
        for variant, pair in expected.items():
            if saved[variant].keys() != pair.keys():
                raise ValueError("Missing outlet shape")
            for shape, cfg in pair.items():
                data = saved[variant][shape]
                if data["acoustics"] != cfg or [r["hz"] for r in data["rows"]] != cfg["grid_hz"]:
                    raise ValueError("Invalid cached slot input or grid")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-slot"), sensitivity.fixture(), sys.modules[__name__]))
