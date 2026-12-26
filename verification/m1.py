"""Run with python verification/m1.py. Synthetic cases from docs/03-acoustic-theory.md."""
import cmath
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
import time
import tracemalloc
import uuid


def positive(value):
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Expected finite positive value")
    return value


def volume(value, unit):
    if unit not in ("L", "m³"):
        raise ValueError("Expected L or m³")
    return positive(value / 1000 if unit == "L" else value)


def sealed(fs_hz, qts, vas_m3, vb_m3):
    scale = math.sqrt(1 + positive(vas_m3) / positive(vb_m3))
    return positive(positive(fs_hz) * scale), positive(positive(qts) * scale)


def sum_pressures(grid_hz, rate_hz, sources):
    """Sources are (RMS Pa, polarity, delay in samples), referenced to sample zero."""
    positive(rate_hz)
    if not grid_hz or len(sources) != 2:
        raise ValueError("Expected a grid and two sources")
    rows = []
    previous = 0
    for hz in grid_hz:
        if not previous < hz <= rate_hz / 2:
            raise ValueError("Invalid frequency grid")
        previous = positive(hz)
        pressures = []
        for amplitude, polarity, delay in sources:
            if polarity not in (-1, 1) or type(delay) is not int or delay < 0:
                raise ValueError("Invalid polarity or sample delay")
            phase = -math.tau * hz * delay / rate_hz
            pressures.append(positive(amplitude) * polarity * cmath.exp(1j * phase))
        total = sum(pressures)
        if not cmath.isfinite(total):
            raise ValueError("Nonfinite pressure")
        rows.append(dict(hz=hz, sources=pressures, total=total))
    return rows


def inputs():
    return dict(
        box=dict(fs_hz=30, qts=0.35, vas_m3=volume(30, "L"), vb_m3=volume(10, "L")),
        grid_hz=[500, 1000, 2000], rate_hz=96000,
        cases={"aligned": [[1, 1, 0], [1, 1, 0]],
               "reversed": [[1, 1, 0], [1, -1, 0]],
               "delayed": [[1, 1, 0], [1, 1, 48]]},
        refinements=[8, 16, 32], scalar_limit=0.001, null_limit=1e-6,
        boundary="rigid lossless sealed box, negligible series resistance",
        timing="common sample zero, exp(+jωt), positive delay lags",
    )


def impedance_reference(box, steps):
    # Unit moving mass. Normalize the compliance so free-air reactance vanishes at Fs.
    omega = math.tau * box["fs_hz"]
    resistance = omega / box["qts"]
    stiffness = omega**2 + omega**2 * box["vas_m3"] / box["vb_m3"]
    low, high = 0, 4 * omega
    if stiffness >= high**2:
        raise ValueError("Resonance outside reference bracket")
    for _ in range(steps):
        mid = (low + high) / 2
        if mid - stiffness / mid < 0:
            low = mid
        else:
            high = mid
    root = (low + high) / 2
    return root / math.tau, root / resistance


def sampled_reference(hz, rate, sources, count):
    # Project real delayed cosines over one period onto the RMS fundamental.
    samples = []
    for n in range(count):
        angle = math.tau * n / count
        pressure = sum(a * sign * math.cos(angle - math.tau * delay * hz / rate)
                       for a, sign, delay in sources)
        samples.append(pressure * complex(math.cos(angle), -math.sin(angle)))
    return 2 * sum(samples) / count


def solve(config, history=None):
    if config["grid_hz"] != [500, 1000, 2000]:
        raise ValueError("Incomplete or unexpected fixture grid")
    fc, qtc = sealed(**config["box"])
    grid = config["grid_hz"]
    cases = {name: sum_pressures(grid, config["rate_hz"], sources)
             for name, sources in config["cases"].items()}
    for rows in cases.values():
        if [row["hz"] for row in rows] != grid:
            raise ValueError("Incomplete grid")
    if history is None:
        history = []
    for count in config["refinements"]:
        ref_fc, ref_q = impedance_reference(config["box"], count)
        error = max(abs(ref_fc / fc - 1), abs(ref_q / qtc - 1))
        residual = 0
        for name, rows in cases.items():
            sources = config["cases"][name]
            for row in rows:
                ref = sampled_reference(row["hz"], config["rate_hz"], sources, count)
                scale = sum(map(abs, row["sources"]))
                residual = max(residual, abs(row["total"] - ref) / scale)
        history.append(dict(count=count, fc_hz=ref_fc, qtc=ref_q,
                            relative_error=error, normalized_complex_error=residual))
    if len(history) < 3 or any(
        not (level["relative_error"] <= config["scalar_limit"]
             and level["normalized_complex_error"] <= config["null_limit"])
        for level in history[-2:]
    ):
        raise ValueError("Reference did not converge")
    gain_db = 20 * math.log10(abs(cases["aligned"][1]["total"]))
    nulls = [cases["reversed"][1], cases["delayed"][1]]
    cancellation = max(abs(row["total"]) / sum(map(abs, row["sources"])) for row in nulls)
    if cancellation > config["null_limit"]:
        raise ValueError("Cancellation gate failed")
    if max(abs(fc / 60 - 1), abs(qtc / 0.70 - 1),
           abs(gain_db / 6.0206 - 1)) > config["scalar_limit"]:
        raise ValueError("Analytic fixture gate failed")
    return dict(fc_hz=fc, qtc=qtc, gain_db=gain_db, cancellation=cancellation,
                pressures=cases, convergence=history)


def encode(data):
    return json.dumps(data, sort_keys=True, allow_nan=False,
                      default=lambda z: [z.real, z.imag]).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def environment_lock():
    return dict(python=sys.version, implementation=sys.implementation.name,
                os=platform.system(), cpu=platform.machine(), dependencies=[])


def cache_key(config, model=None):
    files = [digest(Path(__file__).read_bytes())]
    if model is not None:
        files.append(digest(Path(model.__file__).read_bytes()))
        if hasattr(model, "dependencies"):
            files.append(model.dependencies())
    return digest(encode([config, files, environment_lock()]))


def peak_resident_bytes():
    if sys.platform != "win32":
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return peak if sys.platform == "darwin" else peak * 1024

    import ctypes

    class Counters(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ulong), ("faults", ctypes.c_ulong),
                    ("peak", ctypes.c_size_t), ("remaining", ctypes.c_size_t * 7)]

    counters = Counters()
    size = ctypes.sizeof(counters)
    current_process = ctypes.c_void_p(-1)
    if not ctypes.windll.psapi.GetProcessMemoryInfo(current_process, ctypes.byref(counters), size):
        raise ctypes.WinError()
    return counters.peak


def read_cache(root, cached, key, config, model=None):
    # The index only points to a completed run. Verify its manifest and raw bytes.
    index = json.loads(cached.read_bytes())
    source_id = index["run_id"]
    if uuid.UUID(hex=source_id).hex != source_id:
        raise ValueError("Invalid cache run ID")
    source = root / source_id
    manifest_bytes = (source / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    raw = (source / "raw.json").read_bytes()
    if (digest(manifest_bytes) != index["manifest_sha256"]
            or manifest["run_id"] != source_id or manifest["status"] != "pass"
            or manifest["cache_hit"] or manifest["cache_key"] != key
            or manifest["input_sha256"] != digest(encode(config))
            or manifest["inputs"] != config
            or manifest["output_sha256"]["raw.json"] != digest(raw)):
        raise ValueError("Invalid cache entry")
    result = json.loads(raw)
    if encode(result) != raw or result["convergence"] != manifest["convergence"]:
        raise ValueError("Invalid cached result")
    if model is not None:
        model.validate_result(config, result)
    elif (set(result["pressures"]) != set(config["cases"])
            or any([row["hz"] for row in rows] != config["grid_hz"]
                   for rows in result["pressures"].values())):
        raise ValueError("Invalid cached result")
    return source_id, raw, result["convergence"]


def run(root, config, model=None):
    started = time.perf_counter()
    run_id = uuid.uuid4().hex
    folder = root / run_id
    folder.mkdir(parents=True)
    key = source_id = None
    history = []
    recorded_inputs = config
    failure = None
    checksums = {}
    tracemalloc.start()
    try:
        try:
            key = cache_key(config, model)
        except (ValueError, TypeError):
            # Keep invalid numeric inputs identifiable without emitting nonstandard JSON.
            recorded_inputs = json.loads(json.dumps(config), parse_constant=str)
            raise
        cached = root / (key + ".json")
        if cached.exists():
            source_id, raw, history = read_cache(root, cached, key, config, model)
        else:
            raw = encode((solve if model is None else model.solve)(config, history))
        (folder / "raw.json").write_bytes(raw)
        checksums["raw.json"] = digest(raw)
    except (ValueError, ArithmeticError, KeyError, TypeError, OSError) as exc:
        failure = exc
    finally:
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=Path(__file__).resolve().parents[1])

    manifest = dict(
        run_id=run_id, utc=datetime.now(timezone.utc).isoformat(),
        git_sha=git("rev-parse", "HEAD").decode().strip(),
        dirty_patch_sha256=digest(git("diff", "--binary", "HEAD")),
        input_sha256=digest(encode(recorded_inputs)), inputs=recorded_inputs,
        cache_key=key, cache_hit=source_id is not None, cache_source_run_id=source_id,
        source_ids=["docs/03-acoustic-theory.md cases 1 and 5"],
        uncertainty="exact synthetic inputs", validity="linear ideal cases on listed grid",
        seed=None, environment_lock=environment_lock(),
        solver="analytic sealed box and coherent sum", solver_sha256=digest(Path(__file__).read_bytes()),
        precision="binary64", cpu=platform.machine(), gpu=None, mesh=None,
        units="Hz, m³, dimensionless Q, RMS Pa [real, imaginary], samples",
        convergence=history, warnings=[str(failure)] if failure else [],
        status="failed" if failure else "pass", runtime_s=time.perf_counter()-started,
        peak_process_resident_bytes=peak_resident_bytes(),
        peak_traced_python_bytes=peak, output_sha256=checksums)
    if model is not None:
        manifest.update(model.metadata(recorded_inputs))
        manifest["solver_sha256"] = digest(Path(model.__file__).read_bytes())
        if hasattr(model, "dependencies"):
            manifest["dependencies"] = model.dependencies()
        if failure is None:
            manifest["warnings"].extend(json.loads(raw)["imported"]["warnings"])
    path = folder / "manifest.json"
    path.write_bytes(encode(manifest))
    if json.loads(path.read_bytes()) != manifest:
        raise ValueError("Manifest round trip failed")
    if failure:
        raise failure
    if source_id is None:
        temporary = folder / "cache.tmp"
        temporary.write_bytes(encode(dict(run_id=run_id, manifest_sha256=digest(path.read_bytes()))))
        temporary.replace(cached)
    return path


if __name__ == "__main__":
    print(run(Path("runs/m1"), inputs()))
