"""Offline 24-case synthetic comparison and first-pass packaging screen."""
import csv
import json
import math
from pathlib import Path
import sys

import m1
import m2
import m3_compare as acoustics
import m3_sweep as sweep

DESIGN = "designs/reference-monitor-01/m3-layout.json"
SIZES = ("6.5", "8")
POINTS = (33, 40, 63, 100)


def fixture(size, litres):
    layout = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    cfg = acoustics.fixture(litres)
    driver = cfg["driver"]
    driver.update(model=f"Synthetic {size} inch", sample_id=f"M3-{size}",
                  source="verification/m3_pairs.py:fixture, adapted from M2")
    if size == "8":
        for key, value in dict(Sd=220, Mms=35, Cms=0.35, Rms=2.2, Bl=9.5, Le=0.7).items():
            driver["parameters"][key]["value"] = value
        driver["parameters"]["Fs"]["value"] = 1 / (math.tau * math.sqrt(0.035 * 0.00035))
    return dict(size=size, acoustics=cfg, layout=layout)


def dependencies():
    return dict(acoustics.dependencies(), acoustics_sha256=m1.digest(Path(acoustics.__file__).read_bytes()))


def metadata(config):
    info = acoustics.metadata(config["acoustics"])
    info["source_ids"].extend([DESIGN, "verification/m3_pairs.py:fixture"])
    info["uncertainty"] = "Exact synthetic dimensions and parameters. Real fit and tolerances unknown."
    return info


def packaging(config):
    """Check a vertical pair with rear accessories or a straight direct-fed line."""
    cfg, layout = config["acoustics"], config["layout"]
    driver = layout["drivers"][config["size"]]
    dimensions = {**driver, **{k: v for k, v in layout.items() if k.endswith(("_mm", "_L"))}}
    for name, value in dimensions.items():
        m2.number(value, 0)
        if name != "electronics_L":
            m1.positive(value)
    piston = m2.quantity("Sd", cfg["driver"]["parameters"]["Sd"])[0]
    if (driver["cutout_mm"] >= driver["frame_mm"]
            or piston > math.pi*(driver["cutout_mm"]/2000)**2
            or cfg["radiator_area_m2"] > math.pi*(layout["radiator_frame_mm"]/2000)**2):
        raise ValueError("Invalid piston or cutout")
    frame, cutout, depth = (driver[k] / 1000 for k in ("frame_mm", "cutout_mm", "depth_mm"))
    edge, gap, wall, clearance = (layout[k] / 1000 for k in
                                  ("edge_mm", "gap_mm", "wall_mm", "rear_clearance_mm"))
    width, height = frame + 2*edge, 2*frame + gap + 2*edge
    volume = cfg["air_m3"]
    output = {}
    for load in acoustics.LOADS:
        solid = dict(drivers=2*driver["displacement_L"]/1000,
                     structure=layout["structure_L"]/1000,
                     electronics=layout["electronics_L"]/1000, vent_wall=0, radiator=0)
        required = depth + clearance
        reasons = []
        if load == "vented":
            radius = math.sqrt(cfg["duct_area_m2"]/math.pi)
            outside = radius + layout["vent_wall_mm"]/1000
            solid["vent_wall"] = math.pi*(outside**2 - radius**2)*cfg["duct_length_m"]
            if 2*outside + 2*edge > width:
                reasons.append("vent flange width")
            required += cfg["duct_length_m"] + 2*radius
        if load == "passive_radiator":
            solid["radiator"] = layout["radiator_displacement_L"]/1000
            if layout["radiator_frame_mm"]/1000 + 2*edge > width:
                reasons.append("radiator flange width")
            required += layout["radiator_depth_mm"]/1000 + m2.quantity(
                "Xmax", cfg["driver"]["parameters"]["Xmax"])[0]
        gross = volume + sum(solid.values())
        if load == "tapered_line":
            # Two circular cutouts in a rectangular opening with the specified centre spacing.
            minimum = cutout * (frame + gap + cutout)
            margin = cfg["inlet_m2"] - minimum
            if margin < 0:
                reasons.append("direct inlet area")
            # A separate mounting transition would need its own volume and acoustic model.
            outer = None
            units = "m²"
        else:
            internal_depth = gross / (width * height)
            margin = internal_depth - required
            if margin < 0:
                reasons.append("rear clearance")
            outer = [width + 2*wall, height + 2*wall, internal_depth + 2*wall]
            units = "m"
        output[load] = dict(status="conflict" if reasons else "conditional", reasons=reasons,
                            margin=margin, margin_unit=units, solid_m3=solid,
                            gross_internal_m3=gross, outer_m=outer)
    return output


def solve(config, history):
    if config["size"] not in SIZES or config["acoustics"]["air_m3"] not in (0.025, 0.04, 0.06):
        raise ValueError("Unknown comparison case")
    if config["acoustics"]["driver"]["sample_id"] != f'M3-{config["size"]}':
        raise ValueError("Driver and layout size mismatch")
    fit = packaging(config)
    result = acoustics.solve(config["acoustics"], history)
    result["packaging"] = fit
    return result


def validate_result(config, result):
    acoustics.validate_result(config["acoustics"], result)
    if result["packaging"] != packaging(config):
        raise ValueError("Invalid cached fit")


def run(root):
    records = []
    cases = []
    for size in SIZES:
        for litres in sweep.VOLUMES:
            cfg = fixture(size, litres)
            path = m1.run(root, cfg, sys.modules[__name__])
            manifest = json.loads(path.read_bytes())
            raw = path.with_name("raw.json").read_bytes()
            if m1.digest(raw) != manifest["output_sha256"]["raw.json"]:
                raise ValueError("Raw trace checksum mismatch")
            data = json.loads(raw)
            driver = data["imported"]["si"]
            chart = sweep.plot(litres, data["loads"], driver["drive"], driver["Xmax"], size)
            path.with_name("comparison.svg").write_bytes(chart)
            cases.append(dict(size=size, litres=litres, run_id=manifest["run_id"],
                              manifest_sha256=m1.digest(path.read_bytes()), chart_sha256=m1.digest(chart)))
            for load in acoustics.LOADS:
                fit = data["packaging"][load]
                rows = data["loads"][load]
                worst = min(rows, key=lambda r: r["max_v_rms"])
                for row in rows:
                    if row["hz"] in POINTS:
                        records.append(dict(size_in=size, litres=litres, loading=load, fit=fit["status"],
                                            conflict=", ".join(fit["reasons"]), margin=fit["margin"],
                                            margin_unit=fit["margin_unit"], hz=row["hz"], limit=row["limit"],
                                            spl_db=20*math.log10(row["max_pa"]/20e-6),
                                            voltage_v=row["max_v_rms"], current_a=abs(sweep.current(row, driver["drive"])),
                                            delay_ms=row["delay_s"]*1000, worst_hz=worst["hz"],
                                            min_voltage_v=worst["max_v_rms"], worst_limit=worst["limit"]))
    folder = root / (cases[-1]["run_id"] + "-summary")
    folder.mkdir()
    table = folder / "limits.csv"
    with table.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)
    index = folder / "index.json"
    index.write_bytes(m1.encode(dict(cases=cases, table_sha256=m1.digest(table.read_bytes()),
                                     plotter_sha256=m1.digest(Path(sweep.__file__).read_bytes()))))
    return index


if __name__ == "__main__":
    print(run(Path("runs/m3-pairs")))
