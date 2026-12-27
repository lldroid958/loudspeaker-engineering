"""Synthetic single and dual passive radiators at fixed net air volume."""
import json
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m2
import m3_compare as model
import m3_low_frequency as lf
import m3_tuning as tuning

DESIGN = "designs/reference-monitor-01/m3-radiators.json"


def fixture():
    config = lf.fixture()
    config["radiators"] = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    config.update(passive_band_hz=[5, 50], passive_grid_hz=[i/20 for i in range(100, 1001)])
    return config


def dependencies():
    return dict(lf.dependencies(), lf_sha256=m1.digest(Path(lf.__file__).read_bytes()))


def metadata(config):
    info = lf.metadata(config)
    info["source_ids"].append(DESIGN)
    info.update(validity="10–120 Hz coupled synthetic pairs, 5–50 Hz blocked-cone passive subsystem",
                solver="Common radiator displacement checked against individual piston force balance",
                boundary="Rigid common air cavity, coherent compact sources, identical passive pistons")
    return info


def equivalent(base, area, count):
    """Sum the forces of identical passive pistons moving together."""
    if type(count) is not int or count < 1:
        raise ValueError("Expected a positive integer radiator count")
    return dict(base, radiator_area_m2=count*m1.positive(m2.number(area)),
                radiator_mass_kg=count*base["radiator_mass_kg"],
                radiator_loss_N_s_m=count*base["radiator_loss_N_s_m"],
                radiator_compliance_m_N=base["radiator_compliance_m_N"]/count)


def individual(base, driver, area, count, omega):
    """Solve one displacement per moving element with a shared cavity spring."""
    s = 1j*omega
    ze = driver["Re"] + s*driver["Le"]
    active = (driver["Mms"]*s**2 + driver["Rms"]*s + 1/driver["Cms"]
              + driver["Bl"]**2*s/ze)
    passive = (base["radiator_mass_kg"]*s**2 + base["radiator_loss_N_s_m"]*s
               + 1/base["radiator_compliance_m_N"])
    areas = np.array([driver["Sd"]]*2 + [-area]*count)
    stiffness = base["density_kg_m3"]*base["c_m_s"]**2/base["air_m3"]
    matrix = np.broadcast_to(stiffness*np.outer(areas, areas),
                             (len(s), len(areas), len(areas))).astype(complex)
    for i in range(len(areas)):
        matrix[:, i, i] += active if i < 2 else passive
    rhs = np.zeros((len(s), len(areas), 1), complex)
    rhs[:, :2, 0] = (driver["Bl"]*driver["drive"]/ze)[:, None]
    try:
        x = np.linalg.solve(matrix, rhs)[:, :, 0]
    except np.linalg.LinAlgError as exc:
        raise ValueError("Singular piston system") from exc
    return dict(cone_m_s=s*x[:, 0], secondary_m3_s=s*area*x[:, 2:].sum(axis=1),
                pressure_pa=base["density_kg_m3"]*s**2*(x@areas)*np.exp(-s/base["c_m_s"])/(4*math.pi))


def variants(config):
    study = config["radiators"]
    for name, base in config["cases"].items():
        for count in study["counts"]:
            for cm2 in study["areas_cm2"]:
                yield f"{name}/{count}x{cm2}", base, cm2/10000, count


def solve(config, history):
    if config != fixture():
        raise ValueError("Incomplete or changed radiator study")
    return solve_variants(config, history, variants(config))


def solve_variants(config, history, scenarios):
    cases = {}
    for name, base, area, count in scenarios:
        cfg = equivalent(base, area, count)
        driver = model.validate(cfg)["si"]
        if driver["Xmax"] != config["radiators"]["stroke_mm_per_radiator"]/1000:
            raise ValueError("Expected matched peak stroke limits")
        checks = []
        history.append(dict(case=name, checks=checks))
        data = tuning.passive(cfg, config, checks)
        rows = model.solve(cfg, checks, (tuning.LOAD,))["loads"][tuning.LOAD]
        grid = cfg["grid_hz"]
        reference = individual(base, driver, area, count, math.tau*np.array(grid))
        model.compare({k: np.array([row[k] for row in rows]) for k in reference},
                      reference, grid, checks, "individual pistons", 1e-10)
        point = rows[grid.index(33)]
        scale = point["max_v_rms"]/driver["drive"]
        data.update(rows=rows, count=count, unit_area_m2=area, equivalent=cfg,
                    spl_33_db=20*math.log10(point["max_pa"]/20e-6),
                    limited_cone_33_m=scale*point["cone_peak_m"],
                    limited_radiator_33_m=scale*point["radiator_peak_m"])
        cases[name] = data
    return dict(reference=model.REFERENCE, cases=cases, convergence=history, imported=dict(warnings=[]))


def validate_result(config, result):
    validate_variants(config, result, variants(config))


def validate_variants(config, result, scenarios):
    expected = {key: equivalent(base, area, count) for key, base, area, count in scenarios}
    tuning.validate_result(dict(config, cases=expected), result)
    for key, cfg in expected.items():
        if result["cases"][key]["equivalent"] != cfg:
            raise ValueError("Cached radiator geometry mismatch")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-radiators"), fixture(), sys.modules[__name__]))
