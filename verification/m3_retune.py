"""Batch blocked-cone tuning targets alongside each unchanged radiator pair."""
import json
import math
from pathlib import Path
import sys

import m1
import m2
import m3_radiators as study

DESIGN = "designs/reference-monitor-01/m3-retune.json"


def fixture():
    config = study.fixture()
    config["retune"] = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    return config


def dependencies():
    return dict(study.dependencies(), radiators_sha256=m1.digest(Path(study.__file__).read_bytes()))


def metadata(config):
    info = study.metadata(config)
    info["source_ids"].append(DESIGN)
    return info


def variants(config):
    plan = config["retune"]
    count = plan["count"]
    area = plan["unit_area_cm2"]/10000
    targets = [m1.positive(m2.number(f)) for f in plan["targets_hz"]]
    low, high = config["passive_band_hz"]
    if not targets or len(set(targets)) != len(targets) or any(
            not low < f < high for f in targets):
        raise ValueError("Expected distinct targets inside passive bracket")
    for name, base in config["cases"].items():
        yield name+"/baseline", base, area, count
        # Each suspension acts on one piston. All pistons compress the same air.
        air = base["density_kg_m3"]*base["c_m_s"]**2/base["air_m3"]
        stiffness = 1/base["radiator_compliance_m_N"] + count*area**2*air
        for target in targets:
            mass = stiffness/(math.tau*target)**2
            yield f"{name}/{target}Hz", dict(base, radiator_mass_kg=mass), area, count


def validate_result(config, result):
    study.validate_variants(config, result, variants(config))
    for name in config["cases"]:
        for target in config["retune"]["targets_hz"]:
            case = result["cases"][f"{name}/{target}Hz"]
            if not abs(case["tuning_hz"]-target) <= config["tolerances_hz"][-1]:
                raise ValueError("Missed blocked-cone tuning target")


def solve(config, history):
    if config != fixture():
        raise ValueError("Incomplete or changed retuning fixture")
    result = study.solve_variants(config, history, variants(config))
    validate_result(config, result)
    return result


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-retune"), fixture(), sys.modules[__name__]))
