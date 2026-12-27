"""Offline passive-radiator tuning and in-band checks for both synthetic pairs."""
import math
from pathlib import Path
import sys

import m1
import m3
import m3_compare as model
import m3_pairs as pairs
import m3_sweep as sweep

LOAD = "passive_radiator"


def fixture():
    cases = {f"{size}/{litres}": pairs.fixture(size, litres)["acoustics"]
             for size in pairs.SIZES for litres in sweep.VOLUMES}
    return dict(cases=cases, passive_band_hz=[5, 30], tolerances_hz=[1e-6, 1e-7],
                iterations=64, slope_step_hz=0.001, passive_grid_hz=[i/20 for i in range(100, 601)])


def dependencies():
    return dict(pairs.dependencies(), pairs_sha256=m1.digest(Path(pairs.__file__).read_bytes()),
                zero_solver_sha256=m1.digest(Path(m3.__file__).read_bytes()))


def metadata(config):
    info = model.metadata({})
    info.update(solver="Passive flow zeros and coupled driver matrix comparison",
                boundary="Rigid cavity and passive piston, blocked active cones for tuning",
                validity="5–30 Hz passive subsystem only, 20–120 Hz coupled synthetic pairs",
                uncertainty="Exact synthetic inputs, physical uncertainties unknown")
    info["source_ids"].append("verification/m3_pairs.py:fixture")
    return info


def passive(cfg, settings, checks):
    # Mechanical stiffness with the driven pistons stationary.
    stiffness = (1/cfg["radiator_compliance_m_N"] + cfg["density_kg_m3"]*cfg["c_m_s"]**2
                 * cfg["radiator_area_m2"]**2/cfg["air_m3"])
    mass = cfg["radiator_mass_kg"]
    reference = math.sqrt(stiffness/mass)/math.tau
    loss = cfg["radiator_loss_N_s_m"]
    peak_squared = stiffness/mass - loss**2/(2*mass**2)
    if peak_squared <= 0:
        raise ValueError("No positive passive flow gain peak")
    peak_reference = math.sqrt(peak_squared)/math.tau
    ideal = dict(cfg, radiator_loss_N_s_m=0)

    def ratio(case, hz):
        return model.boundary(case, math.tau*hz, LOAD, 0, False)[1]

    def gain_slope(hz):
        # Stationary point of squared injected flow per unit radiator flow.
        step = settings["slope_step_hz"]
        def difference(h):
            return abs(ratio(cfg, hz+h))**2 - abs(ratio(cfg, hz-h))**2
        return 8*difference(step) - difference(2*step)

    low, high = settings["passive_band_hz"]
    for tol in settings["tolerances_hz"]:
        root = m3.zero(lambda hz: ratio(ideal, hz).real, low, high, tol, settings["iterations"])
        margin = 2*settings["slope_step_hz"]
        peak = m3.zero(gain_slope, low+margin, high-margin, tol, settings["iterations"])
        checks.append(dict(tolerance_hz=tol, root_hz=root, peak_hz=peak,
                           tuning_error_hz=abs(root-reference), gain_peak_error_hz=abs(peak-peak_reference)))
        if abs(root-reference) > tol or abs(peak-peak_reference) > tol:
            raise ValueError("Passive reference disagreement")
    traces = [dict(hz=f, lossless_flow_ratio=ratio(ideal, f), damped_flow_ratio=ratio(cfg, f))
              for f in settings["passive_grid_hz"]]
    return dict(reference_hz=reference, tuning_hz=root, damped_gain_peak_hz=peak,
                peak_reference_hz=peak_reference, passive_rows=traces)


def solve(config, history):
    if config != fixture():
        raise ValueError("Incomplete or modified tuning fixture")
    results = {}
    for name, cfg in config["cases"].items():
        checks = []
        history.append(dict(case=name, checks=checks))
        model.validate(cfg)
        data = passive(cfg, config, checks)
        rows = model.solve(cfg, checks, (LOAD,))["loads"][LOAD]
        low, high = cfg["driver"]["valid_hz"]
        data.update(in_driver_band=low <= data["reference_hz"] <= high, rows=rows,
                    cone_min_bin_hz=min(rows, key=lambda row: row["cone_peak_m"])["hz"],
                    spl_max_bin_hz=max(rows, key=lambda row: abs(row["pressure_pa"]))["hz"])
        results[name] = data
    return dict(reference=model.REFERENCE, cases=results, convergence=history, imported=dict(warnings=[]))


def validate_result(config, result):
    if result["reference"] != model.REFERENCE or result["cases"].keys() != config["cases"].keys():
        raise ValueError("Invalid cached comparison")
    for name, case in result["cases"].items():
        if ([row["hz"] for row in case["rows"]] != config["cases"][name]["grid_hz"]
                or [row["hz"] for row in case["passive_rows"]] != config["passive_grid_hz"]):
            raise ValueError("Incomplete tuning grid")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-tuning"), fixture(), sys.modules[__name__]))
