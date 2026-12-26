"""Recheck the original conflicts with alternative synthetic layouts."""
import json
import math
from pathlib import Path
import sys

import m1
import m3_compare as model
import m3_pairs as pairs
import m3_sweep as sweep

DESIGN = "designs/reference-monitor-01/m3-alternatives.json"


def fixture():
    design = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    cases = {}
    for size in pairs.SIZES:
        for litres in sweep.VOLUMES:
            base = pairs.fixture(size, litres)
            for load, fit in pairs.packaging(base).items():
                if fit["status"] == "conflict":
                    cases[f"{size}/{litres}/{load}"] = dict(base=base, load=load)
    return dict(design=design, cases=cases)


def dependencies():
    return dict(pairs.dependencies(), pairs_sha256=m1.digest(Path(pairs.__file__).read_bytes()))


def metadata(config):
    info = model.metadata({})
    info.update(source_ids=info["source_ids"] + [pairs.DESIGN, DESIGN, "verification/m3_pairs.py:fixture"],
                mesh=[256, 512, 1024, 2048], uncertainty="Exact synthetic geometry, real tolerances unknown",
                boundary="Rigid walls, ideal open ends, compact sources, no radiation feedback")
    return info


def alternative(base, load):
    cfg = dict(base["acoustics"])
    layout = base["layout"]
    driver = layout["drivers"][base["size"]]
    before = pairs.packaging(base)[load]
    if before["status"] != "conflict":
        raise ValueError("Expected a baseline conflict")
    edge, wall, clearance = (layout[k]/1000 for k in ("edge_mm", "wall_mm", "rear_clearance_mm"))
    frame = driver["frame_mm"]/1000
    width = frame + 2*edge
    height = 2*frame + layout["gap_mm"]/1000 + 2*edge
    depth = driver["depth_mm"]/1000
    volume = cfg["air_m3"]
    solid = dict(before["solid_m3"])
    details = {}
    if load == "vented":
        # The duct starts flush with the inner wall, so its air and wall are outside the cavity.
        length = cfg["duct_length_m"]
        bore = 2*math.sqrt(cfg["duct_area_m2"]/math.pi)
        outer = bore + 2*layout["vent_wall_mm"]/1000
        cavity = volume - length*cfg["duct_area_m2"]
        internal = (cavity + sum(solid.values()) - solid["vent_wall"])/(width*height)
        projection = length - wall
        margins = dict(rear=internal-depth-clearance-bore, flange=width-outer-2*edge,
                       projection=projection)
        details.update(cavity_m3=cavity, projection_m=projection, free_space_behind_m=projection+bore)
    elif load == "passive_radiator":
        width = layout["radiator_frame_mm"]/1000 + 2*edge
        internal = (volume + sum(solid.values()))/(width*height)
        stroke = model.validate(cfg)["si"]["Xmax"]
        margins = dict(rear=internal-depth-clearance-layout["radiator_depth_mm"]/1000-stroke,
                       flange=width-frame-2*edge)
    elif load == "tapered_line":
        # Spread the displaced volume over the entrance as an equivalent air length.
        area = width*height
        entrance = depth + clearance
        air = area*entrance - sum(solid.values())
        if not 0 < air < volume:
            raise ValueError("Invalid entrance air budget")
        cfg.update(inlet_m2=area, entrance_m=air/area, sections=[256, 512, 1024, 2048],
                   line_length_m=2*(volume-air)/(area+cfg["outlet_m2"]))
        internal = entrance + cfg["line_length_m"]
        cutout = driver["cutout_mm"]/1000
        margins = dict(inlet_width=width-cutout, inlet_height=height-frame-layout["gap_mm"]/1000-cutout,
                       outlet_height=cfg["outlet_m2"]/width)
        details.update(entrance_air_m3=air, entrance_physical_m=entrance,
                       taper_m=cfg["line_length_m"], outlet_height_m=cfg["outlet_m2"]/width)
    else:
        raise ValueError("Unexpected loading")
    model.validate(cfg)
    fit = dict(before=before, internal_m=[width, height, internal],
               envelope_m=[width+2*wall, height+2*wall, internal+2*wall+details.get("projection_m", 0)],
               margins_m=margins, status="conditional" if min(margins.values()) >= 0 else "conflict",
               details=details, solid_m3=solid)
    return cfg, fit


def solve(config, history):
    if config != fixture():
        raise ValueError("Incomplete or changed baseline or layout")
    results = {}
    for name, case in config["cases"].items():
        base, load = case["base"], case["load"]
        cfg, fit = alternative(base, load)
        checks = []
        history.append(dict(case=name, checks=checks))
        result = model.solve(cfg, checks, (load,))
        rows = result["loads"][load]
        worst = min(rows, key=lambda row: row["max_v_rms"])
        results[name] = dict(fit=fit, acoustics=cfg, rows=rows, worst_hz=worst["hz"],
                             min_voltage_v=worst["max_v_rms"], limit=worst["limit"])
    return dict(imported=dict(warnings=[]), reference=model.REFERENCE, cases=results, convergence=history)


def validate_result(config, result):
    if result["reference"] != model.REFERENCE or result["cases"].keys() != config["cases"].keys():
        raise ValueError("Invalid cached cases")
    for name, case in config["cases"].items():
        cfg, fit = alternative(case["base"], case["load"])
        saved = result["cases"][name]
        if (saved["fit"] != fit or saved["acoustics"] != cfg
                or [row["hz"] for row in saved["rows"]] != cfg["grid_hz"]):
            raise ValueError("Invalid cached layout or grid")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-alternatives"), fixture(), sys.modules[__name__]))
