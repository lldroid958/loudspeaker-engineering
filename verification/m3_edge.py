"""Matched synthetic velocity profiles and outlet edge resistances."""
import json
import math
from pathlib import Path
import sys

import m1
import m3_slot as slot

DESIGN = "designs/reference-monitor-01/m3-edge.json"


def fixture():
    cfg = slot.sensitivity.fixture()
    cfg["edge"] = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    return cfg


def dependencies():
    return dict(slot.dependencies(), slot_sha256=m1.digest(Path(slot.__file__).read_bytes()))


def metadata(config):
    info = slot.metadata(config)
    info["source_ids"].append(DESIGN)
    info.update(boundary="Baffled slot, height-weighted Rayleigh load and series edge resistance",
                validity="20–120 Hz, k times diagonal ≤ 1, linear in-phase height profiles",
                uncertainty="Synthetic profiles and resistances, physical values unknown")
    return info


def scenarios(config, base):
    study = config["edge"]
    slots = dict(slot.variants(config, base))
    cfg = slots[f'folded_{study["bend_resistance"]}']["slot"]
    for profile, coefficient in study["profiles"].items():
        for resistance in study["edge_resistance"]:
            yield f"{profile}/{resistance}", dict(cfg, slot_profile=coefficient, edge_resistance=resistance)


def peak_factor(coefficient):
    return math.sqrt(2)*max(1-coefficient, 1+coefficient/2)


def solve(config, history):
    if config != fixture():
        raise ValueError("Incomplete or changed edge study")
    cases = {}
    for name, base in config["cases"].items():
        cases[name] = {}
        for variant, cfg in scenarios(config, base):
            checks = []
            history.append(dict(case=name, variant=variant, checks=checks))
            if cfg["edge_resistance"] == 0:
                slot.radiation_checks(cfg, checks)
            data = slot.trace(cfg, checks)
            factor = peak_factor(cfg["slot_profile"])
            for row in data["rows"]:
                row["local_peak_m_s"] = factor*abs(row["limited_outlet_m_s"])
            data["peak_33_m_s"] = factor*data["velocity_33_m_s"]
            worst = max(data["rows"], key=lambda row: row["local_peak_m_s"])
            data.update(band_peak_m_s=worst["local_peak_m_s"], band_peak_hz=worst["hz"])
            cases[name][variant] = data
    return dict(imported=dict(warnings=[]), reference=slot.model.REFERENCE, cases=cases, convergence=history)


def validate_result(config, result):
    if result["reference"] != slot.model.REFERENCE or result["cases"].keys() != config["cases"].keys():
        raise ValueError("Invalid edge comparison")
    for name, base in config["cases"].items():
        expected = dict(scenarios(config, base))
        saved = result["cases"][name]
        if saved.keys() != expected.keys():
            raise ValueError("Missing edge scenario")
        for variant, cfg in expected.items():
            data = saved[variant]
            if data["acoustics"] != cfg or [r["hz"] for r in data["rows"]] != cfg["grid_hz"]:
                raise ValueError("Invalid cached profile or grid")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-edge"), fixture(), sys.modules[__name__]))
