"""Synthetic lossless loading checks from docs/03-acoustic-theory.md."""
import math
from pathlib import Path
import sys

import m1

REFERENCE = "exp(+jωt), t=0 at open end, 1 m³/s RMS outward flow, p_open=0"


def fixture():
    return dict(c_m_s=343, density_kg_m3=1.2, area_m2=0.001,
                volume_m3=0.05, effective_length_m=0.2, line_length_m=2,
                grid_hz=list(range(1, 251)), sections=[1, 2, 4, 8],
                tolerance_hz=1e-7, iterations=64, scalar_limit=0.001,
                complex_limit=1e-10, reference=REFERENCE)


def metadata(config):
    return dict(source_ids=["docs/03-acoustic-theory.md cases 2 and 3", "M3 synthetic geometry"],
                solver="lossless duct cascade and bracketed reactance zeros",
                uncertainty="exact synthetic inputs", validity="1–250 Hz, plane waves",
                boundary="rigid cavity with ideal open vent, closed-open uniform line",
                units="SI, Hz, complex RMS [real, imaginary]", reference=REFERENCE)


def duct(f, length, sections, c, density, area):
    # Propagate from the pressure node toward the inlet using Zc-normalized pressure.
    angle = math.tau * f * length / (c * sections)
    cosine, sine = math.cos(angle), 1j * math.sin(angle)
    pressure, flow = 0j, 1+0j
    for _ in range(sections):
        pressure, flow = cosine * pressure + sine * flow, sine * pressure + cosine * flow
    return pressure * density * c / area, flow


def zero(function, low, high, tolerance, iterations):
    left, right = function(low), function(high)
    if not all(map(math.isfinite, (left, right))) or left * right >= 0:
        raise ValueError("Invalid zero bracket")
    for _ in range(iterations):
        middle = (low + high) / 2
        value = function(middle)
        if not math.isfinite(value):
            raise ValueError("Nonfinite residual")
        if value == 0 or high - low <= tolerance:
            return middle
        if left * value < 0:
            high = middle
        else:
            low, left = middle, value
    raise ValueError("Unconverged zero")


def validate(config):
    expected = fixture()
    if config.keys() != expected.keys():
        raise ValueError("Missing or unexpected SI inputs")
    for name, value in config.items():
        if name in ("grid_hz", "sections", "reference"):
            if value != expected[name]:
                raise ValueError("Invalid grid, sections or timing")
        else:
            if type(value) not in (int, float):
                raise ValueError("Invalid numeric input")
            m1.positive(value)
    if type(config["iterations"]) is not int or any(
            type(n) is not int for n in config["sections"]):
        raise ValueError("Expected integer counts")
    if any(config[k] > expected[k] for k in ("scalar_limit", "complex_limit", "tolerance_hz")):
        raise ValueError("Relaxed numerical gate")


def solve(config, history):
    validate(config)
    c, density, area = (config[k] for k in ("c_m_s", "density_kg_m3", "area_m2"))
    length, vent, volume = (config[k] for k in ("line_length_m", "effective_length_m", "volume_m3"))
    grid = config["grid_hz"]
    if c / (4 * vent) <= grid[-1]:
        raise ValueError("Vent pole inside grid")
    impedance = density * c / area
    compliance = volume / (density * c**2)
    helmholtz = c * math.sqrt(area / (volume * vent)) / math.tau
    modes = [odd * c / (4 * length) for odd in (1, 3, 5)]

    def vent_row(f):
        pressure, flow = duct(f, vent, 1, c, density, area)
        reactance = pressure / flow + 1 / (1j * math.tau * f * compliance)
        return dict(hz=f, pressure_pa=pressure, flow_m3_s=flow,
                    velocity_m_s=flow / area, series_pa_s_m3=reactance)

    rows = [vent_row(f) for f in grid]
    tuning = []
    for tolerance in (config["tolerance_hz"], config["tolerance_hz"] / 10):
        frequency = zero(lambda f: vent_row(f)["series_pa_s_m3"].imag,
                         grid[0], grid[-1], tolerance, config["iterations"])
        tuning.append(frequency)
        history.append(dict(tolerance_hz=tolerance, vent_hz=frequency,
                            relative_error=abs(frequency / helmholtz - 1)))
    if (history[-1]["relative_error"] > config["scalar_limit"]
            or abs(tuning[0] - tuning[1]) > config["tolerance_hz"]):
        raise ValueError("Vent limit or refinement failed")

    levels = []
    baseline = previous = None
    for count in config["sections"]:
        def response(f):
            return duct(f, length, count, c, density, area)

        samples = [response(f) for f in grid]
        # Independent standing-wave solution from equal counterpropagating waves.
        errors = []
        for f, (pressure, flow) in zip(grid, samples):
            phase = math.tau * f * length / c
            errors.append(max(abs(pressure / impedance - 1j * math.sin(phase)),
                              abs(flow - math.cos(phase))))
        if baseline is None:
            baseline = previous = samples

        def difference(other):
            return max(max(abs(p - q) / impedance, abs(u - v))
                       for (p, u), (q, v) in zip(samples, other))

        checks = dict(sections=count, reference_error=max(errors),
                      split_error=difference(baseline), refinement_error=difference(previous))
        history.append(checks)
        if max(errors + [checks["split_error"], checks["refinement_error"]]) > config["complex_limit"]:
            raise ValueError("Line complex agreement failed")
        previous = samples
        for tolerance in (config["tolerance_hz"], config["tolerance_hz"] / 10):
            found = [zero(lambda f: response(f)[1].real, a, b, tolerance, config["iterations"])
                     for a, b, first, second in zip(grid, grid[1:], samples, samples[1:])
                     if first[1].real * second[1].real < 0]
            history.append(dict(sections=count, tolerance_hz=tolerance, modes_hz=found))
            if len(found) != len(modes) or any(abs(a-b) > tolerance for a, b in zip(found, modes)):
                raise ValueError("Missing or inaccurate line modes")
        levels.append(dict(sections=count, rows=[dict(hz=f, pressure_pa=p, flow_m3_s=u)
                                                 for f, (p, u) in zip(grid, samples)]))
    return dict(imported=dict(warnings=[]), reference=REFERENCE, convergence=history,
                helmholtz_hz=helmholtz, vent_rows=rows, line_reference_hz=modes, line=levels)


def validate_result(config, result):
    validate(config)
    if (result["reference"] != REFERENCE
            or [level["sections"] for level in result["line"]] != config["sections"]):
        raise ValueError("Invalid cached timing or sections")
    for rows in [result["vent_rows"], *(level["rows"] for level in result["line"])]:
        if [row["hz"] for row in rows] != config["grid_hz"]:
            raise ValueError("Incomplete cached grid")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3"), fixture(), sys.modules[__name__]))
