"""Compare plenum-fed lines with the original direct-feed predictions offline."""
import json
import math
from pathlib import Path
import sys

import m1
import m3_compare as model
import m3_pairs as pairs
import m3_sweep as sweep

DESIGN = "designs/reference-monitor-01/m3-plenum.json"
LINE = "tapered_line"


def fixture():
    design = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    cases = {}
    for size in pairs.SIZES:
        for litres in sweep.VOLUMES:
            base = pairs.fixture(size, litres)
            if pairs.packaging(base)[LINE]["status"] == "conflict":
                cases[f"{size}/{litres}"] = base
    return dict(design=design, cases=cases)


def metadata(config):
    info = model.metadata({})
    info.update(source_ids=info["source_ids"] + [pairs.DESIGN, DESIGN, "verification/m3_pairs.py:fixture"],
                mesh=[32, 64, 128, 256], boundary="Compact chamber, ideal junction and open outlet",
                uncertainty="Exact synthetic dimensions; physical tolerances unknown")
    return info


def dependencies():
    return dict(pairs.dependencies(), pairs_sha256=m1.digest(Path(pairs.__file__).read_bytes()))


def layouts(base):
    original = base["acoustics"]
    fit = pairs.packaging(base)[LINE]
    layout = base["layout"]
    driver = layout["drivers"][base["size"]]
    edge, gap, wall, clearance = (layout[k]/1000 for k in
                                 ("edge_mm", "gap_mm", "wall_mm", "rear_clearance_mm"))
    frame = driver["frame_mm"]/1000
    width, height = frame + 2*edge, 2*frame + gap + 2*edge
    depth = driver["depth_mm"]/1000 + clearance
    chamber = width*height*depth - sum(fit["solid_m3"].values())
    volume = original["air_m3"]
    if not 0 < chamber < volume:
        raise ValueError("Insufficient air budget for chamber and line")
    fraction = (volume-chamber)/volume
    variants = {"original": (original, fit)}
    for variant in ("fixed_length", "fixed_areas"):
        cfg = dict(original, plenum_m3=chamber)
        if variant == "fixed_length":
            cfg["inlet_m2"] *= fraction
            cfg["outlet_m2"] *= fraction
        else:
            cfg["line_length_m"] *= fraction
        model.validate(cfg)
        inlet = cfg["inlet_m2"]/width
        outlet = cfg["outlet_m2"]/width
        # The duct starts at the chamber's inner rear face and traverses its rear panel.
        margins = dict(throat_edge_m=(height-inlet)/2-edge, outlet_height_m=outlet,
                       exposed_path_m=cfg["line_length_m"]-wall,
                       basket_clearance_m=depth-driver["depth_mm"]/1000-clearance)
        screen = dict(status="conditional" if min(margins.values()) >= -1e-12 else "conflict",
                      chamber_internal_m=[width, height, depth], chamber_air_m3=chamber,
                      duct_air_m3=volume-chamber, throat_height_m=inlet, outlet_height_m=outlet,
                      envelope_m=[width+2*wall, height+2*wall, depth+wall+cfg["line_length_m"]],
                      margins=margins, solid_m3=fit["solid_m3"])
        variants[variant] = (cfg, screen)
    return variants


def solve(config, history):
    if config != fixture():
        raise ValueError("Missing or modified comparison inputs")
    cases = {}
    for name, base in config["cases"].items():
        cases[name] = {}
        for variant, (cfg, fit) in layouts(base).items():
            checks = []
            history.append(dict(case=name, variant=variant, checks=checks))
            result = model.solve(cfg, checks, (LINE,))
            rows = result["loads"][LINE]
            point = rows[cfg["grid_hz"].index(33)]
            worst = min(rows, key=lambda r: r["max_v_rms"])
            cases[name][variant] = dict(fit=fit, acoustics=cfg, rows=rows,
                                        spl_33_db=20*math.log10(point["max_pa"]/20e-6),
                                        voltage_33_v=point["max_v_rms"], limit_33=point["limit"],
                                        min_voltage_v=worst["max_v_rms"], worst_hz=worst["hz"])
    return dict(imported=dict(warnings=[]), cases=cases, reference=model.REFERENCE, convergence=history)


def validate_result(config, result):
    if result["reference"] != model.REFERENCE or result["cases"].keys() != config["cases"].keys():
        raise ValueError("Invalid cached comparison")
    for name, base in config["cases"].items():
        variants = layouts(base)
        if result["cases"][name].keys() != variants.keys():
            raise ValueError("Incomplete variants")
        for variant, (cfg, fit) in variants.items():
            saved = result["cases"][name][variant]
            if (saved["acoustics"] != cfg or saved["fit"] != fit
                    or [row["hz"] for row in saved["rows"]] != cfg["grid_hz"]):
                raise ValueError("Invalid cached geometry or grid")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-plenum"), fixture(), sys.modules[__name__]))
