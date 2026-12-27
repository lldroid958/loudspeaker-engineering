"""Offline sine sweep with fixed upstream gain and analog high-pass protection."""
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m2
import m3_compare as model
import m3_retune as batch
import m3_radiators as study
import m3_tuning as tuning

DESIGN = "designs/reference-monitor-01/m3-protection.json"
REFERENCE = model.REFERENCE.replace("both terminals", "both filter inputs")


def fixture():
    cfg = batch.fixture()
    plan = json.loads((Path(__file__).resolve().parents[1] / DESIGN).read_bytes())
    cfg["retune"]["targets_hz"] = plan.pop("targets_hz")
    cfg.update(protection=plan, subdivisions_per_hz=[32, 64], peak_tolerance_mm=0.001)
    return cfg


def dependencies():
    return dict(batch.dependencies(), retune_sha256=m1.digest(Path(batch.__file__).read_bytes()))


def metadata(config):
    info = batch.metadata(config)
    info["source_ids"].append(DESIGN)
    info.update(reference=REFERENCE, solver="Dual piston response and analog Butterworth high-pass",
                units="Hz, V RMS, peak mm per piston, g per radiator, dB re 20 µPa, complex SI RMS")
    return info


def highpass(f, cutoff):
    s = 1j*f/m1.positive(m2.number(cutoff))
    h = s**4/((s*s+math.sqrt(2-math.sqrt(2))*s+1)*(s*s+math.sqrt(2+math.sqrt(2))*s+1))
    if not np.allclose(abs(h), 1/np.sqrt(1+(cutoff/f)**8), rtol=1e-12, atol=0):
        raise ValueError("High-pass magnitude disagreement")
    return h


def screen(config, name, base, area, count, checks):
    cfg = study.equivalent(base, area, count)
    driver = model.validate(cfg)["si"]
    target = int(name.split("/")[-1][:-2])
    passive = tuning.passive(cfg, config, checks)
    if not abs(passive["tuning_hz"]-target) <= config["tolerances_hz"][-1]:
        raise ValueError("Missed tuning")
    lo, hi = cfg["driver"]["valid_hz"]
    coarse, fine = config["subdivisions_per_hz"]
    f = np.arange(lo*fine, hi*fine+1)/fine
    w = math.tau*f
    response = model.response(cfg, driver, w, tuning.LOAD)
    reference = study.individual(base, driver, area, count, w)
    model.compare({k: response[k] for k in reference}, reference, f.tolist(), checks,
                  "individual pistons", 1e-10)
    keep = slice(None, None, fine//4)
    passive.update(grid_hz=f[keep].tolist(), unfiltered={k: v[keep].tolist() for k,v in response.items()})
    rows = []
    size, litres, _ = name.split("/")
    for cutoff in config["protection"]["butterworth4_hz"]:
        h = highpass(f, cutoff)
        gain = abs(h)
        if not np.all(gain <= 1):
            raise ValueError("Drive ceiling exceeded")
        motion = 1000*math.sqrt(2)*gain/w
        cone = motion*abs(response["cone_m_s"])
        pr = motion*abs(response["secondary_m3_s"])/cfg["radiator_area_m2"]
        peaks = np.array([cone.max(), pr.max()])
        previous = np.array([x[::fine//coarse].max() for x in (cone, pr)])
        delta = float(max(abs(peaks-previous)))
        checks.append(dict(cutoff_hz=cutoff, peak_change_mm=delta))
        if not delta <= config["peak_tolerance_mm"]:
            raise ValueError("Unconverged stroke")
        i = (33-lo)*fine
        for limit in config["protection"]["unit_peak_mm"]:
            bounds = [1000*driver["Xmax"], m1.positive(m2.number(limit))]
            if np.any((peaks > bounds) != (previous > bounds)):
                raise ValueError("Unstable stroke classification")
            failed = "+".join(k for k, x, b in zip(("woofer","radiator"), peaks, bounds) if x > b)
            rows.append(dict(pair_in=size, net_l=int(litres), tuning_hz=target,
                             mass_g=1000*base["radiator_mass_kg"], highpass_hz=cutoff,
                             radiator_limit_mm=limit, status=failed or "feasible",
                             woofer_mm=float(peaks[0]), woofer_hz=float(f[cone.argmax()]),
                             radiator_mm=float(peaks[1]), radiator_hz=float(f[pr.argmax()]),
                             volts_33_rms=float(driver["drive"]*gain[i]),
                             spl_33_db=None if failed else 20*math.log10(
                                 abs(response["pressure_pa"][i]*h[i])/20e-6)))
    return passive, rows


def variants(config):
    return (item for item in batch.variants(config) if not item[0].endswith("/baseline"))


def solve(config, history):
    if config != fixture():
        raise ValueError("Changed protection study")
    cases, rows = {}, []
    for name, base, area, count in variants(config):
        checks = []
        history.append(dict(case=name, checks=checks))
        cases[name], group = screen(config, name, base, area, count, checks)
        rows.extend(group)
    # Store complex factors once. Multiply each unfiltered trace by H for the protected trace.
    grid = np.array(next(iter(cases.values()))["grid_hz"])
    filters = {str(fc): highpass(grid, fc).tolist() for fc in config["protection"]["butterworth4_hz"]}
    result = dict(cases=cases, filters=filters, scenarios=rows, imported=dict(warnings=[]),
                  reference=REFERENCE, convergence=history)
    validate_result(config, result)
    return result


def validate_result(config, result):
    grid = next(iter(config["cases"].values()))["grid_hz"]
    plan = config["protection"]
    expected = {name for name, *_ in variants(config)}
    if result["reference"] != REFERENCE or set(result["cases"]) != expected:
        raise ValueError("Incomplete response set")
    for case in result["cases"].values():
        if (case["grid_hz"] != grid or len(case["unfiltered"]) != 6
                or any(len(v) != len(grid) for v in case["unfiltered"].values())
                or [r["hz"] for r in case["passive_rows"]] != config["passive_grid_hz"]):
            raise ValueError("Incomplete grid")
    if {k: len(v) for k,v in result["filters"].items()} != {str(c): len(grid) for c in plan["butterworth4_hz"]}:
        raise ValueError("Missing filter")
    keys = {(name, fc, mm) for name in expected for fc in plan["butterworth4_hz"] for mm in plan["unit_peak_mm"]}
    rows = result["scenarios"]
    actual = {(f"{r['pair_in']}/{r['net_l']}/{r['tuning_hz']}Hz", r["highpass_hz"], r["radiator_limit_mm"])
              for r in rows}
    if keys != actual or len(rows) != len(keys):
        raise ValueError("Incomplete sweep")


if __name__ == "__main__":
    path = m1.run(Path("runs/m3-protection"), fixture(), sys.modules[__name__])
    rows = json.loads(path.with_name("raw.json").read_bytes())["scenarios"]
    for filename, subset in [("all", rows), ("feasible", [r for r in rows if r["status"] == "feasible"])]:
        with path.with_name(filename+".csv").open("w", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(subset)
    print(path)
