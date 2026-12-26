"""Free-air small-signal impedance, exp(+jωt), RMS terminal voltage reference."""
import math
import re
from pathlib import Path
import sys

import m1

UNITS = {
    "Re": {"ohm": 1}, "Le": {"H": 1, "mH": 1e-3},
    "Mms": {"kg": 1, "g": 1e-3}, "Cms": {"m/N": 1, "mm/N": 1e-3},
    "Rms": {"N s/m": 1}, "Bl": {"N/A": 1, "T m": 1},
    "Fs": {"Hz": 1}, "Sd": {"m²": 1, "cm²": 1e-4},
    "Vas": {"m³": 1, "L": 1e-3}, "Xmax": {"m": 1, "mm": 1e-3},
    "drive": {"V RMS": 1, "mV RMS": 1e-3},
}
REQUIRED = ("Re", "Le", "Mms", "Cms", "Rms", "Bl")
REFERENCE = "exp(+jwt), RMS, terminal voltage at t=0"


def number(value, minimum=None):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Expected finite number")
    if minimum is not None and value < minimum:
        raise ValueError("Value below minimum")
    return value


def parse_zma(text, expected_hz, *, max_gap_hz=1.0):
    """Convert Hz, ohms, degrees under REFERENCE. Require the declared native bins."""
    if number(max_gap_hz) <= 0:
        raise ValueError("Expected positive maximum spacing")
    expected = [number(f) for f in expected_hz]
    if len(expected) < 2 or expected[0] <= 0 or any(
            a >= b for a, b in zip(expected, expected[1:])):
        raise ValueError("Invalid declared grid")
    trace = []
    for line_number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith(("*", ";")):
            continue
        fields = line.split()
        if len(fields) != 3 or any(not re.fullmatch(
                r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?", token)
                for token in fields):
            raise ValueError(f"Line {line_number}: expected three decimal columns")
        hz, magnitude, degrees = map(float, fields)
        if not all(map(math.isfinite, (hz, magnitude, degrees))) or min(hz, magnitude) <= 0:
            raise ValueError(f"Line {line_number}: invalid frequency, magnitude or phase")
        if trace:
            previous = trace[-1][0]
            if hz <= previous:
                raise ValueError(f"Line {line_number}: frequencies must increase")
            if hz - previous > max_gap_hz:
                raise ValueError(f"Grid gap between {previous} and {hz} Hz")
        index = len(trace)
        if index >= len(expected) or hz != expected[index]:
            raise ValueError(f"Line {line_number}: grid gap or unexpected bin at {hz} Hz")
        angle = math.radians(degrees)
        trace.append([hz, magnitude * math.cos(angle), magnitude * math.sin(angle)])
    if len(trace) != len(expected):
        raise ValueError(f"Incomplete grid: missing bins from {expected[len(trace)]} Hz")
    return trace


def zma_config(driver, sample, path, expected_hz, *, max_gap_hz=1.0):
    """Build a manifest-ready comparison using the original file's frequency values."""
    if sample["reference"] != REFERENCE or sample["unit"] != "ohm":
        raise ValueError("Incompatible ZMA phase reference or impedance unit")
    raw = Path(path).read_bytes()
    trace = parse_zma(raw.decode("utf-8-sig"), expected_hz, max_gap_hz=max_gap_hz)
    return dict(driver=driver, grid_hz=[row[0] for row in trace],
                held_out=dict(sample, trace=trace, zma_sha256=m1.digest(raw),
                              max_gap_hz=max_gap_hz))


def quantity(name, entry):
    if entry is None:
        return None, None
    if set(entry) != {"value", "unit", "uncertainty"} or entry["unit"] not in UNITS[name]:
        raise ValueError(f"Invalid quantity or unit for {name}")
    scale = UNITS[name][entry["unit"]]
    value = number(entry["value"], 0) * scale
    if value == 0 and name != "Le":
        raise ValueError(f"Zero {name}")
    error = entry["uncertainty"]
    return number(value), None if error is None else number(number(error, 0) * scale)


def import_driver(record):
    kind = record["kind"]
    if kind not in ("nominal", "measured", "synthetic"):
        raise ValueError("Unknown record kind")
    for field in ("manufacturer", "model", "source", "revision", "sample_id"):
        value = record.get(field)
        if value is None and field == "sample_id" and kind == "nominal":
            continue
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing {field}")
    if kind == "nominal" and record.get("sample_id") is not None:
        raise ValueError("Nominal record cannot identify a measured unit")
    if set(record["parameters"]) - UNITS.keys():
        raise ValueError("Unknown parameter")
    values, errors = {}, {}
    for name in UNITS:
        values[name], errors[name] = quantity(name, record["parameters"].get(name))
    band = record.get("valid_hz")
    if band is not None:
        low, high = map(number, band)
        if not 0 < low < high:
            raise ValueError("Invalid frequency limits")
    warnings = []
    derived = None
    if values["Mms"] and values["Cms"]:
        derived = number(1 / (math.tau * math.sqrt(values["Mms"] * values["Cms"])))
        if values["Fs"] and not math.isclose(derived, values["Fs"], rel_tol=0.001):
            warnings.append("Fs differs from Mms/Cms by more than 0.1%, review source")
    return dict(si=values, uncertainty_si=errors, derived_fs_hz=derived, warnings=warnings)


def impedance(p, hz):
    omega = math.tau * hz
    mechanical = p["Rms"] + 1j * (omega * p["Mms"] - 1 / (omega * p["Cms"]))
    z = p["Re"] + 1j * omega * p["Le"] + p["Bl"]**2 / mechanical
    number(z.real)
    number(z.imag)
    return z


def frequency_weighted_rms(grid_hz, errors):
    """Trapezoidal mean square over the sampled span in Hz, without extrapolation."""
    if len(grid_hz) != len(errors) or len(grid_hz) < 2:
        raise ValueError("Expected one error per frequency and at least two points")
    frequencies = [number(f) for f in grid_hz]
    if frequencies[0] <= 0 or any(a >= b for a, b in zip(frequencies, frequencies[1:])):
        raise ValueError("Expected positive increasing frequencies")
    squares = [number(error, 0)**2 for error in errors]
    integral = math.fsum((b - a) * (left + right) / 2
                         for a, b, left, right in zip(frequencies, frequencies[1:],
                                                      squares, squares[1:]))
    return number(math.sqrt(integral / (frequencies[-1] - frequencies[0])))


def compare(config, rows, driver):
    sample = config["held_out"]
    measured = import_driver(sample)
    if (sample["kind"] != "measured" or driver["kind"] == "synthetic"
            or sample.get("valid_hz") is None
            or sample["sample_id"] == driver.get("sample_id")
            or sample["source"] == driver["source"]
            or any(sample[k] != driver[k] for k in ("manufacturer", "model"))
            or sample["reference"] != REFERENCE or sample["unit"] != "ohm"
            or measured["si"]["drive"] != quantity("drive", driver["parameters"]["drive"])[0]):
        raise ValueError("Incompatible or non-independent sample")
    low, high = sample["valid_hz"]
    trace = sample["trace"]
    if len(trace) != len(rows):
        raise ValueError("Incomplete trace")
    residuals = []
    for row, (hz, real, imag) in zip(rows, trace):
        if number(hz) != row["hz"] or not low <= hz <= high:
            raise ValueError("Mismatched measured grid")
        z = complex(number(real), number(imag))
        if z.real <= 0:
            raise ValueError("Invalid passive impedance")
        error = row["predicted"] - z
        row.update(measured=z, residual=error, relative_error=number(abs(error) / abs(z)))
        residuals.append(abs(error))
    return dict(sample=measured, rms_ohm=number(math.hypot(*residuals) / math.sqrt(len(rows))),
                weighted_rms_relative=frequency_weighted_rms(
                    config["grid_hz"], [r["relative_error"] for r in rows]),
                max_ohm=max(residuals), max_relative=max(r["relative_error"] for r in rows))


def solve(config, history):
    driver = config["driver"]
    imported = import_driver(driver)
    p = imported["si"]
    if any(p[k] is None for k in (*REQUIRED, "drive")) or driver.get("valid_hz") is None:
        raise ValueError("Missing model input, drive or validity limits")
    low, high = driver["valid_hz"]
    grid = config["grid_hz"]
    if (len(grid) < 2 or any(not low <= number(f) <= high for f in grid)
            or any(a >= b for a, b in zip(grid, grid[1:]))):
        raise ValueError("Invalid prediction grid")
    rows = [dict(hz=f, predicted=impedance(p, f)) for f in grid]
    history.append(dict(method="closed form", points=len(rows)))
    summary = compare(config, rows, driver) if config.get("held_out") is not None else None
    return dict(imported=imported, reference=REFERENCE, rows=rows,
                residual_summary=summary, convergence=history)


def validate_result(config, result):
    if [r["hz"] for r in result["rows"]] != config["grid_hz"] or result["reference"] != REFERENCE:
        raise ValueError("Invalid cached impedance grid or timing")


def metadata(config):
    driver = config.get("driver") or {}
    if not isinstance(driver, dict):
        driver = {}
    sources = [driver.get("source")]
    if isinstance(config.get("held_out"), dict):
        sources.append(config["held_out"].get("source"))
    return dict(source_ids=sources, solver="free-air lumped impedance",
                uncertainty="absolute input uncertainties in record units, null unknown",
                validity=driver.get("valid_hz"), units="Hz, SI, ohm [real, imaginary]",
                boundary="free air, linear, constant coil inductance", reference=REFERENCE)


def fixture():
    parameters = {}
    for name, value, unit in [
        ("Re", 6, "ohm"), ("Le", 0.5, "mH"), ("Mms", 20, "g"),
        ("Cms", 0.5, "mm/N"), ("Rms", 1.5, "N s/m"), ("Bl", 7, "T m"),
        ("drive", 100, "mV RMS"), ("Fs", 50.33, "Hz"),
    ]:
        parameters[name] = dict(value=value, unit=unit, uncertainty=0)
    driver = dict(kind="synthetic", manufacturer="Synthetic", model="M2",
                  sample_id="fixture-1", source="verification/m2.py:fixture",
                  revision="1", valid_hz=[20, 120], parameters=parameters)
    return dict(driver=driver, grid_hz=list(range(20, 121)))


if __name__ == "__main__":
    print(m1.run(Path("runs/m2"), fixture(), sys.modules[__name__]))
