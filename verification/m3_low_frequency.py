"""Coupled 10–120 Hz synthetic woofer and passive-radiator study."""
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m3
import m3_compare as model
import m3_tuning as tuning


def fixture():
    config = tuning.fixture()
    for cfg in config["cases"].values():
        driver = cfg["driver"]
        driver.update(valid_hz=[10, 120], revision="2", sample_id=driver["sample_id"]+"-LF",
                      source="verification/m3_low_frequency.py:fixture, constant M3 pair parameters")
        cfg["grid_hz"] = [i/4 for i in range(40, 481)]
    config["derivative_steps_hz"] = [0.01, 0.001]
    return config


def dependencies():
    return dict(tuning.dependencies(), tuning_sha256=m1.digest(Path(tuning.__file__).read_bytes()))


def metadata(config):
    info = tuning.metadata(config)
    info["source_ids"].append("verification/m3_low_frequency.py:fixture")
    info.update(validity="10–120 Hz synthetic coupled pairs, 5–30 Hz passive subsystem",
                solver="Passive tuning, coupled acoustic load and independent mechanical displacements",
                uncertainty="Exact synthetic parameters, constant down to 10 Hz by assumption")
    return info


def mechanical(cfg, driver, omega):
    """Solve for cone and radiator displacements directly from force balance."""
    s = 1j*omega
    ze = driver["Re"] + s*driver["Le"]
    sd, sr = driver["Sd"], cfg["radiator_area_m2"]
    stiffness = cfg["density_kg_m3"]*cfg["c_m_s"]**2/cfg["air_m3"]
    active = (driver["Mms"]*s**2 + driver["Rms"]*s + 1/driver["Cms"]
              + driver["Bl"]**2*s/ze + 2*stiffness*sd**2)
    passive = (cfg["radiator_mass_kg"]*s**2 + cfg["radiator_loss_N_s_m"]*s
               + 1/cfg["radiator_compliance_m_N"] + stiffness*sr**2)
    coupling = stiffness*sd*sr
    force = driver["Bl"]*driver["drive"]/ze
    cone = force/(active-2*coupling**2/passive)
    radiator = 2*coupling*cone/passive
    pressure = (cfg["density_kg_m3"]*s**2*(2*sd*cone-sr*radiator)
                * np.exp(-s/cfg["c_m_s"])/(4*math.pi))
    return dict(cone_m_s=s*cone, secondary_m3_s=sr*s*radiator, pressure_pa=pressure)


def extrema(cfg, driver, settings, checks):
    # Refine the low-frequency extrema without probing beyond the validity band.
    results = []
    for step in settings["derivative_steps_hz"]:
        def slope(hz, field):
            omega = math.tau*np.array([hz-step, hz+step])
            values = model.response(cfg, driver, omega, tuning.LOAD)
            motion = abs(values[field]/omega)
            return float(motion[1]-motion[0])

        frequencies = {}
        grid = [10+step, *(f for f in cfg["grid_hz"] if 10 < f < 30), 30-step]
        for field, sign in (("cone_m_s", 1), ("secondary_m3_s", -1)):
            slopes = [sign*slope(f, field) for f in grid]
            brackets = [(a, b) for a, b, left, right in zip(grid, grid[1:], slopes, slopes[1:])
                        if left < 0 < right]
            if len(brackets) != 1:
                raise ValueError("Missing or ambiguous low-frequency extremum")
            frequencies[field] = m3.zero(lambda hz: slope(hz, field), *brackets[0],
                                         settings["tolerances_hz"][-1], settings["iterations"])
        checks.append(dict(step_hz=step, extrema_hz=frequencies))
        results.append(frequencies)
    if any(abs(results[0][key]-results[1][key]) > 0.001 for key in results[0]):
        raise ValueError("Unconverged excursion extrema")
    return results[-1]


def solve(config, history):
    if config != fixture():
        raise ValueError("Incomplete or changed LF study")
    cases = {}
    for name, cfg in config["cases"].items():
        checks = []
        history.append(dict(case=name, checks=checks))
        driver = model.validate(cfg)["si"]
        data = tuning.passive(cfg, config, checks)
        rows = model.solve(cfg, checks, (tuning.LOAD,))["loads"][tuning.LOAD]
        points = extrema(cfg, driver, config, checks)
        probes = dict(tuning=data["tuning_hz"], damped_gain=data["damped_gain_peak_hz"],
                      cone_min=points["cone_m_s"], radiator_max=points["secondary_m3_s"])
        grid = sorted(set(cfg["grid_hz"] + list(probes.values())))
        if grid[0] < 10 or grid[-1] > 120:
            raise ValueError("Outside driver validity")
        omega = math.tau*np.array(grid)
        values = model.response(cfg, driver, omega, tuning.LOAD)
        reference = mechanical(cfg, driver, omega)
        model.compare({k: values[k] for k in reference}, reference, grid, checks,
                      "mechanical force balance", 1e-10)
        # Keep group delay on the regular sweep. Closely spaced probes are for amplitude only.
        samples = model.rows(dict(cfg, grid_hz=grid), driver, omega, tuning.LOAD, values)
        data["probes"] = {}
        for label, hz in probes.items():
            row = samples[grid.index(hz)].copy()
            del row["delay_s"]
            data["probes"][label] = row
        data["rows"] = rows
        cases[name] = data
    return dict(reference=model.REFERENCE, cases=cases, convergence=history, imported=dict(warnings=[]))


def validate_result(config, result):
    tuning.validate_result(config, result)
    for case in result["cases"].values():
        if set(case["probes"]) != {"tuning", "damped_gain", "cone_min", "radiator_max"}:
            raise ValueError("Incomplete coupled probes")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-low-frequency"), fixture(), sys.modules[__name__]))
