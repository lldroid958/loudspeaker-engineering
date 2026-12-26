"""Local diagnostic using the frozen exploratory run. Run from repository root."""
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, "verification")
import m1
import m2

BASE = Path("runs/m2-exploratory/9063834df0ef487b97126a2f9eb341ac")


def checked(path, sha):
    raw = path.read_bytes()
    if m1.digest(raw) != sha:
        raise ValueError(f"Changed input: {path.name}")
    return raw


def inputs():
    sha = "b9ec055d9f97fa1e8b8f14f7f6b593aef4eb79b886e869c5d29f063329815d55"
    manifest = json.loads(checked(BASE / "manifest.json", sha))
    config = manifest["inputs"]
    hashes = config["hashes"]
    checked(Path(m2.__file__), hashes["m2"])
    raw_hash = manifest["output_sha256"]["raw.json"]
    baseline = json.loads(checked(BASE / "raw.json", raw_hash))
    header = checked(Path("artifacts/m2-exploratory/impedance.txt"), hashes["wt3"])
    fields = {line.split()[0]: line.split()[1] for line in header.decode("ascii").splitlines()
              if line.startswith(("Fs ", "Qms "))}
    return dict(base_id=manifest["run_id"], manifest_sha256=sha, raw_sha256=raw_hash,
                hashes=hashes, sources=manifest["source_ids"], grid_hz=config["grid_hz"],
                driver=config["driver"], assumptions=config["assumptions"],
                baseline=baseline["rows"], wt3_fs_hz=float(fields["Fs"]),
                wt3_qms=float(fields["Qms"]), fractions=[0, 0.25, 0.5, 0.75, 1],
                weighting=config["weighting"], holdout="pending")


def metadata(config):
    return dict(source_ids=config["sources"], solver="M2 sensitivity on frozen prediction",
                uncertainty="unknown; diagnostic perturbations only",
                validity="20.159–117.377 Hz sampled span", boundary="assumed free air",
                units="Hz, SI, ohm [real, imaginary], relative fraction", reference=m2.REFERENCE)


def validate_result(config, result):
    if result["reference"] != m2.REFERENCE or len(result["cases"]) != len(config["fractions"])**2:
        raise ValueError("Incomplete sweep")
    for case in result["cases"]:
        if [row["hz"] for row in case["rows"]] != config["grid_hz"]:
            raise ValueError("Incomplete frequency grid")


def solve(config, history):
    imported = m2.import_driver(config["driver"])
    p = imported["si"]
    grid = config["grid_hz"]
    fs0 = imported["derived_fs_hz"]
    fs1 = config["wt3_fs_hz"]
    damping1 = math.tau * fs1 * p["Mms"] / config["wt3_qms"]
    cases = []
    for a in config["fractions"]:
        for b in config["fractions"]:
            fs = fs0 + a * (fs1 - fs0)
            damping = p["Rms"] + b * (damping1 - p["Rms"])
            cms = 1 / (p["Mms"] * (math.tau * fs)**2) if a else p["Cms"]
            trial = dict(p, Cms=cms, Rms=damping)
            rows = []
            for original in config["baseline"]:
                f = original["hz"]
                measured = complex(*original["measured"])
                z = m2.impedance(trial, f)
                if not a and not b and z != complex(*original["predicted"]):
                    raise ValueError("Frozen baseline mismatch")
                s = 1j * math.tau * f
                admittance = damping / p["Bl"]**2 + 1 / (s * cms * p["Bl"]**2) + s * p["Mms"] / p["Bl"]**2
                reference = p["Re"] + s * p["Le"] + 1 / admittance
                if abs(reference - z) > 1e-10:
                    raise ValueError("Independent circuit mismatch")
                error = z - measured
                rows.append(dict(hz=f, predicted=z, residual=error, relative_error=abs(error)/abs(measured)))
            relative = [r["relative_error"] for r in rows]
            rms = m2.frequency_weighted_rms(grid, relative)
            edges = [grid[0]] + [(x+y)/2 for x,y in zip(grid,grid[1:])] + [grid[-1]]
            check = math.sqrt(sum(e**2 * (right-left) for e,left,right in
                                  zip(relative,edges,edges[1:])) / (grid[-1]-grid[0]))
            if abs(rms - check) > 1e-12:
                raise ValueError("Independent weighting mismatch")
            cases.append(dict(fs_fraction=a, damping_fraction=b, fs_hz=fs,
                              cms_m_per_n=cms, rms_n_s_per_m=damping, rows=rows,
                              weighted_rms_relative=rms, max_relative=max(relative),
                              weighted_rms_ohm=m2.frequency_weighted_rms(grid, [abs(r["residual"]) for r in rows])))
    history.append(dict(method="closed form with parallel circuit and midpoint checks",
                        cases=len(cases), points_per_case=len(grid)))
    result = dict(imported=imported, cases=cases, convergence=history, reference=m2.REFERENCE,
                  holdout="pending")
    validate_result(config, result)
    return result


if __name__ == "__main__":
    path = m1.run(Path("runs/m2-sensitivity"), inputs(), sys.modules[__name__])
    print(path)
    cases = json.loads(path.with_name("raw.json").read_bytes())["cases"]
    baseline = cases[0]["weighted_rms_relative"]
    for case in cases:
        value = case["weighted_rms_relative"]
        print(case["fs_fraction"], case["damping_fraction"], round(value*100, 4),
              round(case["max_relative"]*100, 3), round(case["weighted_rms_ohm"], 3),
              round(100*(1-(value/baseline)**2), 3))
    print(cases[-1]["cms_m_per_n"], cases[-1]["rms_n_s_per_m"])
