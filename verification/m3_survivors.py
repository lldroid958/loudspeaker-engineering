"""Conditional rear packaging and matched-pair sensitivity for the protected set."""
import base64
import csv
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m3_compare as model
import m3_low_frequency as lf
import m3_pairs as pairs
import m3_protection as prior

DESIGN = "designs/reference-monitor-01/m3-survivors.json"
FIELDS = ("pressure_pa", "cone_m_s", "secondary_m3_s")


def fixture():
    root = Path(__file__).resolve().parents[1]
    return dict(prior.fixture(), layout=json.loads((root/pairs.DESIGN).read_bytes()),
                screen=json.loads((root/DESIGN).read_bytes()), delay_tol_ms=0.001, ripple_tol_db=0.001)


def dependencies():
    return dict(prior.dependencies(), protection_sha256=m1.digest(Path(prior.__file__).read_bytes()))


def metadata(config):
    info = prior.metadata(config)
    info["source_ids"].extend([DESIGN, pairs.DESIGN])
    info.update(solver="Protected coupled response and mechanical force balance, phase derivative",
                uncertainty="Matched synthetic perturbations, unknown physical distributions and geometry",
                units="Hz, dB re 20 ?Pa, peak mm, L, ms, complex SI RMS base64 <c16 per field")
    return info


def fit(config, size, litres, stroke):
    layout, pr = config["layout"], config["screen"]
    woof = layout["drivers"][size]
    for item in (woof, pr):
        for key in ("frame_mm", "depth_mm", "cutout_mm", "displacement_L"):
            m1.positive(item[key])
        if item["cutout_mm"] >= item["frame_mm"]:
            raise ValueError("Invalid flange")
    if math.pi*(pr["cutout_mm"]/20)**2 < config["retune"]["unit_area_cm2"]:
        raise ValueError("Undersized radiator cutout")
    frame = max(woof["frame_mm"], pr["frame_mm"])
    width = frame+2*layout["edge_mm"]
    height = width+frame+layout["gap_mm"]
    gross = litres+2*(woof["displacement_L"]+pr["displacement_L"])+layout["structure_L"]+layout["electronics_L"]
    depth = gross*1e6/(width*height)
    margin = depth-woof["depth_mm"]-layout["rear_clearance_mm"]-pr["depth_mm"]-stroke
    return dict(gross_l=gross, outer_mm=[x+2*layout["wall_mm"] for x in (width,height,depth)],
                clearance_margin_mm=margin)


def trials(plan):
    delta = m1.positive(plan["fraction"])
    if delta >= 1:
        raise ValueError("Invalid tolerance")
    yield {}
    for signs in itertools.product((1-delta, 1+delta), repeat=len(plan["corners"])):
        yield dict(zip(plan["corners"], signs))
    for key in plan["single"]:
        for factor in (1-delta, 1+delta):
            yield {key: factor}


def metrics(p, cone, pr, step):
    band = slice(23*step, 90*step+1)
    db = 20*np.log10(abs(p[band])/20e-6)
    # Centered phase difference including propagation and filter delay.
    i, j = band.start, band.stop
    delay = -1000*step*np.angle(p[i+1:j+1]*p[i-1:j-1].conj())/(2*math.tau)
    return np.array([cone.max(), pr.max(), db[0], np.ptp(db), delay[0], delay.max()])


def evaluate(cfg, driver, changes, f, h, config):
    cfg, driver = cfg.copy(), driver.copy()
    for key, factor in changes.items():
        target = cfg if key.startswith("radiator_") else driver
        target[key] *= factor
    w = math.tau*f
    response = model.response(cfg, driver, w, "passive_radiator")
    reference = lf.mechanical(cfg, driver, w)
    error = max(float(abs(response[k]-reference[k]).max()/abs(reference[k]).max()) for k in FIELDS)
    if not error <= 1e-10:
        raise ValueError("Mechanical disagreement")
    p, v, u = (h*response[k] for k in FIELDS)
    cone = 1000*math.sqrt(2)*abs(v)/w
    pr = 1000*math.sqrt(2)*abs(u)/(w*cfg["radiator_area_m2"])
    coarse, fine = config["subdivisions_per_hz"]
    values = [metrics(p[::stride], cone[::stride], pr[::stride], fine//stride)
              for stride in (fine//coarse, 1)]
    x = values[-1]
    delta = abs(x-values[0])
    gates = [config[k] for k in ("peak_tolerance_mm", "ripple_tol_db", "delay_tol_ms")]
    if not np.all(delta <= np.repeat(gates, 2)) or not np.isfinite(x).all():
        raise ValueError("Unconverged motion, level or delay")
    for limit in config["protection"]["unit_peak_mm"]:
        bounds = [driver["Xmax"]*1000, limit]
        if np.any((values[0][:2] > bounds) != (x[:2] > bounds)):
            raise ValueError("Unstable classification")
    traces = np.array([p,v,u], dtype="<c16")[:, ::fine//4]
    data = dict(factors=changes, trace=base64.b64encode(traces.tobytes()).decode(),
                woofer_mm=float(x[0]), radiator_mm=float(x[1]), spl33_db=float(x[2]),
                ripple_db=float(x[3]), delay33_ms=float(x[4]), max_delay_ms=float(x[5]))
    return data, [error, *delta.reshape(3, 2).max(axis=1).tolist()]


def screen(config, base, area, count, row, history):
    cfg = prior.study.equivalent(base, area, count)
    driver = model.validate(cfg)["si"]
    fine = config["subdivisions_per_hz"][-1]
    f = np.arange(10*fine,120*fine+1)/fine
    h = prior.highpass(f, row["highpass_hz"])
    if np.any(abs(h) > 1):
        raise ValueError("Voltage limit")
    samples, errors = zip(*(evaluate(cfg, driver, change, f, h, config)
                            for change in trials(config["screen"])))
    nominal = samples[0]
    if any(abs(nominal[a]-row[b]) > 1e-9 for a,b in (
            ("woofer_mm","woofer_mm"), ("radiator_mm","radiator_mm"), ("spl33_db","spl_33_db"))):
        raise ValueError("Baseline drift")
    size, litres = row["pair_in"], row["net_l"]
    limits = config["protection"]["unit_peak_mm"]
    worst = max(x["radiator_mm"] for x in samples)
    required = next((mm for mm in limits if worst <= mm), None)
    geometry = fit(config, size, litres, required or max(limits))
    reasons = []
    if geometry["clearance_margin_mm"] < 0:
        reasons.append("rear clearance")
    if max(x["woofer_mm"] for x in samples) > driver["Xmax"]*1000:
        reasons.append("woofer")
    if required is None:
        reasons.append("radiator")
    summary = {k: row[k] for k in ("pair_in","net_l","tuning_hz","highpass_hz","mass_g")}
    history.append(dict(case=summary.copy(), max_errors=np.max(errors, axis=0).tolist()))
    summary.update(status="+".join(reasons) or "conditional", minimum_pr_mm=required,
                   clearance_margin_mm=geometry["clearance_margin_mm"])
    for k in ("woofer_mm","radiator_mm","spl33_db","ripple_db","delay33_ms","max_delay_ms"):
        summary[k] = nominal[k]
        summary["min_"+k] = min(x[k] for x in samples)
        summary["upper_"+k] = max(x[k] for x in samples)
    return dict(summary=summary, geometry=geometry, samples=list(samples))


def solve(config, history):
    if config != fixture():
        raise ValueError("Changed study")
    cases = {}
    for name, base, area, count in prior.variants(config):
        checks = []
        _, rows = prior.screen(config, name, base, area, count, checks)
        history.append(dict(parent=name, checks=checks))
        for row in rows:
            key = name+"/"+str(row["highpass_hz"])
            if row["status"] == "feasible" and key not in cases:
                cases[key] = screen(config, base, area, count, row, history)
    result = dict(cases=cases, grid_hz=next(iter(config["cases"].values()))["grid_hz"],
                  fields=list(FIELDS), reference=prior.REFERENCE, imported=dict(warnings=[]), convergence=history)
    validate_result(config, result)
    return result


def validate_result(config, result):
    grid = next(iter(config["cases"].values()))["grid_hz"]
    if (len(result["cases"]) != 80 or result["reference"] != prior.REFERENCE
            or result["grid_hz"] != grid or result["fields"] != list(FIELDS)):
        raise ValueError("Incomplete survivor grid")
    for case in result["cases"].values():
        if [x["factors"] for x in case["samples"]] != list(trials(config["screen"])):
            raise ValueError("Incomplete sensitivity set")
        for x in case["samples"]:
            arr = np.frombuffer(base64.b64decode(x["trace"], validate=True), dtype="<c16")
            if arr.size != len(grid)*len(FIELDS) or not np.isfinite(arr).all():
                raise ValueError("Incomplete response")


if __name__ == "__main__":
    path = m1.run(Path("runs/m3-survivors"), fixture(), sys.modules[__name__])
    cases = json.loads(path.with_name("raw.json").read_bytes())["cases"]
    rows = [x["summary"] for x in cases.values()]
    for filename in ("all", "conditional"):
        with path.with_name(filename+".csv").open("w", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(r for r in rows if filename == "all" or r["status"] == filename)
    print(path)
