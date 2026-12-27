"""Fundamental balance for a quadratic slot pressure drop at limited sine drive."""
import json
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m3_compare as model
import m3_edge as edge

DESIGN = "designs/reference-monitor-01/m3-nonlinear.json"


def fixture():
    config = edge.fixture()
    config["quadratic"] = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    return config


def dependencies():
    return dict(edge.dependencies(), edge_sha256=m1.digest(Path(edge.__file__).read_bytes()))


def metadata(config):
    info = edge.metadata(config)
    info["source_ids"].append(DESIGN)
    info.update(solver="Sine fundamental balance, affine terminal response and bisection",
                validity="20–120 Hz isolated tones, fixed profiles, quadratic edge pressure drop",
                uncertainty="Assumed 5 m/s calibration, nonlinear coefficients and profiles unmeasured",
                mesh="128, 256, 512 nominal sections and independent RK4 1024")
    return info


def basis(cfg, driver, omega, count):
    # With outlet flow fixed at unity, all network variables are affine in resistance.
    def normalized(epsilon):
        values = model.response(dict(cfg, edge_resistance=epsilon), driver, omega, "tapered_line", count)
        flow = values["secondary_m3_s"]
        return dict(voltage=driver["drive"]/flow, cone=values["cone_m_s"]/flow,
                    pressure=values["pressure_pa"]/flow, current=values["current_a"]/flow)
    low, high = normalized(0), normalized(1)
    return {k: (low[k], high[k]-low[k]) for k in low}


def balance(network, omega, driver, intercept, slope, tolerance, iterations):
    """Find RMS outlet flow where the first voltage or stroke constraint binds."""
    if not all(math.isfinite(x) and x >= 0 for x in (intercept, slope, tolerance)):
        raise ValueError("Invalid edge coefficients")
    voltage, dv = network["voltage"]
    cone, dc = network["cone"]
    speed_limit = omega*driver["Xmax"]/math.sqrt(2)
    drive = driver["drive"]
    low = np.zeros_like(omega)
    high = 2*drive/abs(voltage+intercept*dv)
    for step in range(iterations):
        amplitude = (low+high)/2
        epsilon = intercept+slope*amplitude
        required = voltage + epsilon*dv
        voltage_ratio = amplitude*abs(required)/drive
        stroke_ratio = amplitude*abs(cone+epsilon*dc)/speed_limit
        residual = np.maximum(voltage_ratio, stroke_ratio)-1
        error = float(np.max(abs(residual)))
        if error <= tolerance:
            flow = amplitude*np.conj(required)/abs(required)
            values = {key: (a+epsilon*b)*flow for key, (a, b) in network.items()}
            values.update(flow=flow, epsilon=epsilon)
            return values, dict(iterations=step+1, residual=error)
        high = np.where(residual > 0, amplitude, high)
        low = np.where(residual > 0, low, amplitude)
    raise ValueError("Unconverged voltage and stroke balance")


def summarize(cfg, driver, values, offsets, checks):
    grid = cfg["grid_hz"]
    index = grid.index(33)
    pressure = values["pressure"]
    if np.any(abs(pressure) == 0) or np.any(abs(values["voltage"][-4:]-driver["drive"]) > 1e-6):
        raise ValueError("Undefined fixed-drive delay")
    delays = [-float(np.angle(pressure[i+1]/pressure[i]))/(2*math.tau*h)
              for i, h in zip((-4, -2), offsets)]
    checks["delay_s"] = delays
    if abs(delays[0]-delays[1]) > 1e-6 or abs(values["voltage"][index]-driver["drive"]) > 1e-6:
        raise ValueError("Unconverged fixed-drive delay")
    peak = edge.peak_factor(cfg["slot_profile"])*abs(values["flow"])/cfg["outlet_m2"]
    worst = int(np.argmax(peak[:len(grid)]))
    return dict(spl_33_db=20*math.log10(abs(pressure[index])/20e-6), delay_33_ms=1000*delays[-1],
                peak_33_m_s=float(peak[index]), band_peak_m_s=float(peak[worst]), worst_hz=grid[worst],
                epsilon_33=float(values["epsilon"][index]),
                trace={k: a.tolist() for k, a in values.items()})


def compare_case(cfg, settings, history):
    driver = model.validate(cfg)["si"]
    offsets = settings["delay_offsets_hz"]
    grid = cfg["grid_hz"] + [33+sign*h for h in offsets for sign in (-1, 1)]
    omega = math.tau*np.array(grid)
    networks = [basis(cfg, driver, omega, count) for count in (128, 256, 512)]
    scale = math.sqrt(2)/(cfg["outlet_m2"]*settings["reference_mean_peak_m_s"])
    results = {}
    for coefficient in settings["coefficients"]:
        for law in ("linear", "quadratic"):
            if coefficient == 0 and law == "quadratic":
                continue
            key = f"{law}/{coefficient}"
            checks = dict(scenario=key, comparisons=[])
            history.append(checks)
            intercept, slope = (coefficient, 0) if law == "linear" else (0, coefficient*scale)
            previous = None
            for count, network in zip((128, 256, 512), networks):
                values, stats = balance(network, omega, driver, intercept, slope,
                                        settings["residual"], settings["iterations"])
                if previous is not None:
                    model.compare(previous, values, grid, checks["comparisons"], f"to {count}", 0.001)
                previous = values
            fine, stats = balance(network, omega, driver, intercept, slope,
                                  settings["residual"]/10, settings["iterations"])
            checks.update(stats)
            model.compare(values, fine, grid, checks["comparisons"], "tightened balance", 1e-7)
            # Independently solve the coupled matrix at the inferred drive and impedance.
            reference = model.response(dict(cfg, edge_resistance=fine["epsilon"]),
                                       dict(driver, drive=abs(fine["voltage"])), omega, "tapered_line", 1024, True)
            fields = dict(pressure="pressure_pa", cone="cone_m_s", current="current_a", flow="secondary_m3_s")
            model.compare({k: fine[k] for k in fields}, {k: reference[v] for k, v in fields.items()},
                          grid, checks["comparisons"], "RK4 coupled balance", 1e-4)
            results[key] = summarize(cfg, driver, fine, offsets, checks)
    return dict(acoustics=cfg, grid_hz=grid, scenarios=results)


def solve(config, history):
    if config != fixture():
        raise ValueError("Incomplete or modified nonlinear study")
    settings = dict(config["quadratic"], coefficients=config["edge"]["edge_resistance"])
    cases = {}
    with np.errstate(all="raise"):
        for name, base in config["cases"].items():
            cases[name] = {}
            for variant, cfg in edge.scenarios(config, base):
                if cfg["edge_resistance"]:
                    continue
                profile = variant.split("/")[0]
                checks = []
                history.append(dict(case=name, profile=profile, checks=checks))
                cases[name][profile] = compare_case(cfg, settings, checks)
    return dict(imported=dict(warnings=[]), reference=model.REFERENCE, cases=cases, convergence=history,
                units="RMS complex [real, imaginary]: voltage V, current A, cone m/s, flow m³/s, pressure Pa; epsilon dimensionless")


def validate_result(config, result):
    if result["reference"] != model.REFERENCE or result["cases"].keys() != config["cases"].keys():
        raise ValueError("Invalid cached study")
    for name, profiles in result["cases"].items():
        if profiles.keys() != config["edge"]["profiles"].keys():
            raise ValueError("Missing profile")
        for case in profiles.values():
            expected = config["cases"][name]["acoustics"]["grid_hz"] + [
                33+sign*h for h in config["quadratic"]["delay_offsets_hz"] for sign in (-1, 1)]
            if case["grid_hz"] != expected or len(case["scenarios"]) != 5:
                raise ValueError("Missing grid or scenario")
            for data in case["scenarios"].values():
                if any(len(a) != len(expected) for a in data["trace"].values()):
                    raise ValueError("Incomplete cached trace")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-nonlinear"), fixture(), sys.modules[__name__]))
