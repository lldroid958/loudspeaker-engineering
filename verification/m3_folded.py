"""Compare three-pass plenum-fed lines against their straight counterparts."""
import json
import math
from pathlib import Path
import sys

import m1
import m2
import m3_compare as model
import m3_plenum as plenum

DESIGN = "designs/reference-monitor-01/m3-folded.json"


def fixture():
    design = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    return dict(design=design, cases=plenum.fixture()["cases"])


def dependencies():
    return dict(plenum.dependencies(), plenum_sha256=m1.digest(Path(plenum.__file__).read_bytes()))


def metadata(config):
    info = plenum.metadata(config)
    info["source_ids"].append(DESIGN)
    info.update(solver="midpoint cascade with annular bend inertance and independent RK4",
                boundary="compact chamber, lossless curved duct, ideal open outlet",
                mesh="32, 64, 128, 256 nominal sections along path; RK4 512 and 1024, rounded up per segment")
    return info


def fold(base, design):
    straight, fit = plenum.layouts(base)["fixed_length"]
    width, height, depth = fit["chamber_internal_m"]
    wall = base["layout"]["wall_mm"]/1000
    edge = base["layout"]["edge_mm"]/1000
    radius, allowance, gap = (m1.positive(m2.number(design[k]))/1000 for k in
                              ("center_radius_mm", "end_allowance_mm", "minimum_gap_mm"))
    length = straight["line_length_m"]
    arc = math.pi*radius
    middle = (length - 2*arc - 2*allowance)/3
    if middle <= 0 or allowance <= wall:
        raise ValueError("Insufficient length for three passes")
    outer_leg = middle + allowance
    starts = [outer_leg, outer_leg + arc + middle]
    bends = [dict(start_m=start, radius_m=radius, width_m=width) for start in starts]
    cfg = dict(straight, bends=bends)
    model.validate(cfg)

    # Coordinates are measured from the plenum inner rear face and its inner top.
    inlet, outlet = fit["throat_height_m"], fit["outlet_height_m"]
    def duct_height(s):
        return inlet + (outlet-inlet)*s/length

    center = edge + inlet/2
    vertical = [center + 2*radius*i for i in range(3)]
    # The maximum height on each curved run occurs at its entrance.
    heights = [duct_height(s) for s in starts]
    margins = dict(throat_edge_m=height-center-inlet/2-edge,
                   front_turn_m=allowance-radius-heights[1]/2-2*wall-gap,
                   rear_turn_m=allowance-radius-heights[0]/2-wall-gap,
                   inner_radius_m=radius-max(heights)/2-wall-gap,
                   upper_gap_m=2*radius-(inlet+heights[0])/2-2*wall-gap,
                   lower_gap_m=2*radius-(heights[0]+heights[1])/2-2*wall-gap)
    if min(margins.values()) < -1e-12:
        raise ValueError("Fold clearance conflict")
    # Bound each turn by its outer radius, including the wall.
    bottom = max(height, vertical[1]+heights[0]/2, vertical[2]+heights[1]/2)
    envelope = [width+2*wall, bottom+2*wall, depth+wall+outer_leg+allowance]
    points = [0, starts[0], starts[0]+arc, starts[1], starts[1]+arc, length]
    volumes = [width*(b-a)*(duct_height(a)+duct_height(b))/2 for a, b in zip(points, points[1:])]
    if not math.isclose(sum(volumes)+fit["chamber_air_m3"], cfg["air_m3"], rel_tol=1e-12):
        raise ValueError("Fold volume mismatch")
    geometry = dict(status="conditional", envelope_m=envelope, margins_m=margins,
                    leg_lengths_m=[outer_leg, middle, outer_leg], bend_length_m=arc,
                    center_heights_m=vertical, bend_centers_m=[[outer_leg, center+radius],
                                                              [allowance, center+3*radius]],
                    section_heights_m=[duct_height(s) for s in points],
                    segment_air_m3=volumes, chamber_air_m3=fit["chamber_air_m3"],
                    solid_m3=fit["solid_m3"], inlet_height_m=inlet, outlet_height_m=outlet)
    return cfg, geometry


def solve(config, history):
    if config != fixture():
        raise ValueError("Missing or modified baseline")
    cases = {}
    for name, base in config["cases"].items():
        straight = plenum.layouts(base)["fixed_length"]
        folded = fold(base, config["design"])
        cases[name] = {}
        for variant, (cfg, geometry) in (("straight", straight), ("folded", folded)):
            checks = []
            history.append(dict(case=name, variant=variant, checks=checks))
            result = model.solve(cfg, checks, (plenum.LINE,))
            rows = result["loads"][plenum.LINE]
            point = rows[cfg["grid_hz"].index(33)]
            cases[name][variant] = dict(acoustics=cfg, fit=geometry, rows=rows,
                                        spl_33_db=20*math.log10(point["max_pa"]/20e-6),
                                        voltage_33_v=point["max_v_rms"], limit_33=point["limit"])
    return dict(imported=dict(warnings=[]), reference=model.REFERENCE, cases=cases, convergence=history)


def validate_result(config, result):
    if result["reference"] != model.REFERENCE or result["cases"].keys() != config["cases"].keys():
        raise ValueError("Invalid cached comparison")
    for name, base in config["cases"].items():
        if set(result["cases"][name]) != {"straight", "folded"}:
            raise ValueError("Incomplete variants")
        for variant, (cfg, fit) in (("straight", plenum.layouts(base)["fixed_length"]),
                                   ("folded", fold(base, config["design"]))):
            saved = result["cases"][name][variant]
            if (saved["fit"] != fit or saved["acoustics"] != cfg
                    or [row["hz"] for row in saved["rows"]] != cfg["grid_hz"]):
                raise ValueError("Invalid cached layout or grid")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-folded"), fixture(), sys.modules[__name__]))
