"""Constrained analog EQ sensitivity for the fixed M3 survivor set."""
import base64
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m3_compare as model
import m3_survivors as parent

DESIGN = "designs/reference-monitor-01/m3-eq.json"
METRICS = ("ripple_db", "woofer_mm", "radiator_mm", "spl33_db", "delay33_ms", "max_delay_ms")


def fixture():
    plan = json.loads((Path(__file__).resolve().parents[1]/DESIGN).read_bytes())
    return dict(parent.fixture(), eq=plan)


def dependencies():
    return dict(parent.dependencies(), survivors_sha256=m1.digest(Path(parent.__file__).read_bytes()))


def metadata(config):
    info = parent.metadata(config)
    info["source_ids"].append(DESIGN)
    info.update(solver="Unity-center cut-only analog EQ, minimax sampled ripple, mechanical cross-check")
    return info


def transfer(f, center, cut_db, q):
    """Constant skirt gain plus a normalized bandpass. Unity at center."""
    if not math.isfinite(cut_db) or cut_db < 0:
        raise ValueError("Expected attenuation")
    a = 10**(-cut_db/20)
    s = 1j*f/m1.positive(center)
    d = s/m1.positive(q)
    return (a*(1+s*s)+d)/(1+s*s+d)


def select(f, levels, plan, checks):
    # Evaluate candidates in blocks. The same filter must serve every trial.
    x = (f/plan["center_hz"]-plan["center_hz"]/f)**2
    best = (math.inf, 0, 1)
    limits = [(0, plan["max_cut_db"]), plan["q_range"]]
    previous = None
    for steps in plan["steps"]:
        axes = []
        for i, ((lo, hi), step) in enumerate(zip(limits, steps)):
            if previous:
                lo = max(lo, best[i+1]-previous[i])
                hi = min(hi, best[i+1]+previous[i])
            axes.append(np.round(np.arange(lo, hi+step/2, step), 8))
        candidates = np.array(np.meshgrid(*axes)).reshape(2, -1).T
        for start in range(0, len(candidates), 64):
            cut, q = candidates[start:start+64].T
            z = x*q[:, None]**2
            db = 10*np.log10((1+10**(-cut[:, None]/10)*z)/(1+z))
            scores = np.ptp(levels[None, :, :]+db[:, None, :], axis=2).max(axis=1)
            i = int(scores.argmin())
            best = min(best, (float(scores[i]), float(cut[i]), float(q[i])))
        checks.append(dict(worst_db=best[0], cut_db=best[1], q=best[2]))
        previous = steps
    if checks[-2]["worst_db"]-best[0] > 0.005:
        raise ValueError("Unconverged EQ search")
    return best


def unpack(sample):
    return np.frombuffer(base64.b64decode(sample["trace"], validate=True), dtype="<c16").reshape(3, -1)


def case(config, key, variant, checks):
    base, area, count = variant
    cfg = parent.prior.study.equivalent(base, area, count)
    driver = model.validate(cfg)["si"]
    size, litres, target, fc = key.split("/")
    rating = config["eq"]["ratings_mm"][key]
    if (rating not in config["protection"]["unit_peak_mm"]
            or int(fc) not in config["protection"]["butterworth4_hz"]
            or parent.fit(config, size, int(litres), rating)["clearance_margin_mm"] < 0):
        raise ValueError("Invalid parent")
    fine = config["subdivisions_per_hz"][-1]
    f = np.arange(10*fine, 120*fine+1)/fine
    hp = parent.prior.highpass(f, int(fc))
    trials = list(parent.trials(config["screen"]))

    def run(h):
        if not np.all(abs(h) <= 1):
            raise ValueError("Voltage ceiling")
        samples, errors = zip(*(parent.evaluate(cfg, driver, t, f, h, config) for t in trials))
        checks.append(dict(max_errors=np.max(errors, axis=0).tolist()))
        return list(samples)

    before = run(hp)
    if (max(s["woofer_mm"] for s in before) > 1000*driver["Xmax"]
            or next(mm for mm in config["protection"]["unit_peak_mm"]
                    if max(s["radiator_mm"] for s in before) <= mm) != rating):
        raise ValueError("Baseline rating drift")
    grid = np.array(cfg["grid_hz"])
    band = (grid >= 33) & (grid <= 100)
    levels = 20*np.log10(np.abs([unpack(s)[0, band] for s in before])/20e-6)
    score, cut, q = select(grid[band], levels, config["eq"], checks)
    center = config["eq"]["center_hz"]
    eq = transfer(f, center, cut, q)
    if not np.all(abs(eq) <= 1+1e-14):
        raise ValueError("Boost")
    after = run(hp*eq)
    # Independent magnitude formula and closed form center group delay.
    delay = 2000*q*(1-10**(-cut/20))/(math.tau*center)
    drift = abs(max(s["ripple_db"] for s in after)-score)
    delay_error = max(abs(b["delay33_ms"]-a["delay33_ms"]-delay) for a,b in zip(before, after))
    checks.append(dict(score_change_db=drift, delay_error_ms=delay_error))
    if drift > 0.01 or delay_error > config["delay_tol_ms"]:
        raise ValueError("EQ reference or grid mismatch")
    if any(abs(a["spl33_db"]-b["spl33_db"]) > 1e-9 for a,b in zip(before, after)):
        raise ValueError("Center level changed")
    feasible = all(s["woofer_mm"] <= 1000*driver["Xmax"] and s["radiator_mm"] <= rating for s in after)
    summary = dict(net_l=int(litres), tuning_hz=int(target[:-2]), highpass_hz=int(fc),
                   rating_mm=rating, cut_db=cut, q=q, added_delay_ms=delay, feasible=feasible,
                   peak_v_rms=float(driver["drive"]*abs(hp*eq).max()))
    for label, samples in (("before", before), ("after", after)):
        for metric in METRICS:
            summary[label+"_"+metric] = samples[0][metric]
            summary[label+"_low_"+metric] = min(x[metric] for x in samples)
            summary[label+"_high_"+metric] = max(x[metric] for x in samples)
    return dict(summary=summary, before=before, after=after)


def solve(config, history):
    if config != fixture():
        raise ValueError("Changed EQ study")
    variants = {name: args for name, *args in parent.prior.variants(config)}
    cases = {}
    for key in config["eq"]["ratings_mm"]:
        checks = []
        history.append(dict(case=key, checks=checks))
        cases[key] = case(config, key, variants[key.rsplit("/", 1)[0]], checks)
    result = dict(cases=cases, grid_hz=next(iter(config["cases"].values()))["grid_hz"],
                  fields=list(parent.FIELDS), reference=parent.prior.REFERENCE,
                  imported=dict(warnings=[]), convergence=history)
    validate_result(config, result)
    return result


def validate_result(config, result):
    grid = next(iter(config["cases"].values()))["grid_hz"]
    if (result["cases"].keys() != config["eq"]["ratings_mm"].keys()
            or result["grid_hz"] != grid or result["reference"] != parent.prior.REFERENCE
            or result["fields"] != list(parent.FIELDS)):
        raise ValueError("Incomplete EQ results")
    for key, data in result["cases"].items():
        if data["summary"]["rating_mm"] != config["eq"]["ratings_mm"][key]:
            raise ValueError("Changed travel rating")
        for label in ("before", "after"):
            if [s["factors"] for s in data[label]] != list(parent.trials(config["screen"])):
                raise ValueError("Incomplete tolerance set")
            for sample in data[label]:
                trace = unpack(sample)
                if trace.shape != (3, len(grid)) or not np.isfinite(trace).all():
                    raise ValueError("Invalid complex trace")


if __name__ == "__main__":
    path = m1.run(Path("runs/m3-eq"), fixture(), sys.modules[__name__])
    cases = json.loads(path.with_name("raw.json").read_bytes())["cases"]
    with path.with_name("comparison.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=next(iter(cases.values()))["summary"])
        writer.writeheader()
        writer.writerows(c["summary"] for c in cases.values())
    print(path)
