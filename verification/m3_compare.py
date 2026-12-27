"""Offline synthetic pair comparison. Run python verification/m3_compare.py."""
from functools import lru_cache
import math
from pathlib import Path
import sys

import numpy as np

import m1
import m2

LOADS = ("sealed", "vented", "passive_radiator", "tapered_line")
REFERENCE = "exp(+jωt), RMS, both terminals at t=0, outward flow, 1 m full space"


def fixture(litres=40):
    volume = m1.volume(litres, "L")
    scale = volume / 0.04
    driver = m2.fixture()["driver"]
    driver["source"] = "verification/m3_compare.py:fixture, adapted from M2"
    for name, value, unit in [("Sd", 150, "cm²"), ("Xmax", 4, "mm"), ("drive", 10, "V RMS")]:
        driver["parameters"][name] = dict(value=value, unit=unit, uncertainty=0)
    return dict(driver=driver, grid_hz=[i / 4 for i in range(80, 481)],
                reference=REFERENCE, c_m_s=343, density_kg_m3=1.2, air_m3=volume,
                duct_area_m2=0.004, duct_length_m=0.25, effective_length_m=0.30,
                radiator_area_m2=0.025, radiator_mass_kg=0.31,
                radiator_compliance_m_N=0.001, radiator_loss_N_s_m=2,
                line_length_m=1.6, entrance_m=0, plenum_m3=0,
                inlet_m2=0.035*scale, outlet_m2=0.015*scale,
                sections=[32, 64, 128, 256], reference_steps=512, bends=[],
                bend_resistance=0, radiation_factor=0, end_correction_radii=0, slot_width_m=0,
                slot_profile=0, edge_resistance=0)


def dependencies():
    return dict(numpy=np.__version__, m2_sha256=m1.digest(Path(m2.__file__).read_bytes()))


def metadata(config):
    band = config.get("driver", {}).get("valid_hz")
    low = 10 if band == [10, 120] else 20
    return dict(source_ids=["docs/03-acoustic-theory.md", "verification/m3_compare.py:fixture",
                            "designs/reference-monitor-01/README.md: exploratory air volumes"],
                uncertainty="exact synthetic inputs, physical uncertainty unknown",
                validity=f"{low}–120 Hz, linear plane waves and compact monopoles",
                solver="coupled pair, lumped loads and midpoint duct cascade",
                boundary="rigid walls, ideal open ends, no radiation feedback",
                reference=REFERENCE, units="SI, complex RMS [real, imaginary], peak m, dB re 20 µPa",
                mesh=config.get("sections"))


def validate(config):
    expected = fixture()
    if config.keys() != expected.keys():
        raise ValueError("Missing or unexpected SI inputs")
    if config["driver"]["valid_hz"] == [10, 120]:
        expected["grid_hz"] = [i / 4 for i in range(40, 481)]
    for key, value in config.items():
        if key == "sections" and value == [256, 512, 1024, 2048]:
            continue
        if key in ("grid_hz", "reference", "sections", "reference_steps"):
            if value != expected[key]:
                raise ValueError("Invalid grid, timing or refinement schedule")
        elif key == "slot_profile":
            if not -0.5 <= m2.number(value) <= 1:
                raise ValueError("Invalid slot profile")
        elif key in ("entrance_m", "plenum_m3", "bend_resistance", "radiation_factor", "slot_width_m", "edge_resistance",
                     "end_correction_radii"):
            m2.number(value, 0)
        elif key == "bends":
            end = 0
            for bend in value:
                if set(bend) != {"start_m", "radius_m", "width_m"}:
                    raise ValueError("Invalid bend dimensions")
                start = m2.number(bend["start_m"], end)
                radius = m1.positive(m2.number(bend["radius_m"]))
                width = m1.positive(m2.number(bend["width_m"]))
                end = start + math.pi*radius
                if end > config["line_length_m"] or config["inlet_m2"] >= 2*radius*width:
                    raise ValueError("Bend outside line or closed inner radius")
        elif key != "driver":
            m1.positive(m2.number(value))
    driver = config["driver"]
    imported = m2.import_driver(driver)
    if (driver["kind"] != "synthetic" or driver["valid_hz"] not in ([10, 120], [20, 120])
            or imported["warnings"] or any(imported["si"][k] is None
                                          for k in (*m2.REQUIRED, "Sd", "Xmax", "drive"))):
        raise ValueError("Incomplete or inconsistent synthetic driver")
    volume = config["air_m3"]
    if (config["edge_resistance"] or config["slot_profile"]) and not config["slot_width_m"]:
        raise ValueError("Slot geometry required")
    if config["slot_width_m"]:
        width = config["slot_width_m"]
        if config["radiation_factor"] or config["end_correction_radii"]:
            raise ValueError("Duplicate radiation load")
        if math.tau*config["grid_hz"][-1]*math.hypot(width, config["outlet_m2"]/width) > config["c_m_s"]:
            raise ValueError("Slot outside k times diagonal ≤ 1")
    if config["bend_resistance"] and not config["bends"]:
        raise ValueError("Bend resistance requires bends")
    if (config["radiation_factor"] or config["end_correction_radii"]) and (
            math.tau*config["grid_hz"][-1]*math.sqrt(config["outlet_m2"]/math.pi)/config["c_m_s"] > 0.25):
        raise ValueError("Outlet outside low-ka range")
    duct = config["duct_area_m2"] * config["duct_length_m"]
    line = (config["line_length_m"] * (config["inlet_m2"] + config["outlet_m2"]) / 2
            + config["entrance_m"] * config["inlet_m2"] + config["plenum_m3"])
    if (duct >= volume or config["effective_length_m"] < config["duct_length_m"]
            or config["inlet_m2"] <= config["outlet_m2"]
            or not math.isclose(line, volume, rel_tol=1e-12)):
        raise ValueError("Invalid air budget or effective length")
    return imported


def propagate(omega, count, independent, length, outlet, inlet, rho, c, p, u, bend=None, loss=0):
    """Integrate one linear area segment from its downstream end."""
    dx = length / count

    def inertia(area):
        if bend is None:
            return 1/area
        radius, width = bend["radius_m"], bend["width_m"]
        half = area/(2*width)
        if independent:
            return 1/(2*width*radius*math.atanh(half/radius))
        return 1/(width*radius*math.log((radius+half)/(radius-half)))

    if independent:
        # Integrate the acoustic momentum and continuity equations directly.
        def derivative(x, pressure, flow):
            area = outlet + (inlet - outlet) * x / length
            series = 1j * omega * rho * inertia(area) + loss*rho*c/(length*area)
            return series * flow, 1j * omega * area * pressure / (rho * c**2)

        for index in range(count):
            x = index * dx
            a, b = derivative(x, p, u)
            d, e = derivative(x + dx/2, p + a*dx/2, u + b*dx/2)
            g, h = derivative(x + dx/2, p + d*dx/2, u + e*dx/2)
            j, k = derivative(x + dx, p + g*dx, u + h*dx)
            p += dx * (a + 2*d + 2*g + j) / 6
            u += dx * (b + 2*e + 2*h + k) / 6
    else:
        cosine, sine = np.cos(omega * dx / c), 1j * np.sin(omega * dx / c)
        for index in range(count):
            area = outlet + (inlet - outlet) * (index + 0.5) / count
            if loss:
                series = 1j * omega * rho * inertia(area) + loss*rho*c/(length*area)
                shunt = 1j * omega * area / (rho*c**2)
                gamma = np.sqrt(series*shunt)
                cosine, sine = np.cosh(gamma*dx), np.sinh(gamma*dx)
                z = series/gamma
            elif bend is None:
                z = rho * c / area
            else:
                factor = math.sqrt(area*inertia(area))
                cosine, sine = np.cos(omega*dx*factor/c), 1j*np.sin(omega*dx*factor/c)
                z = rho*c*factor/area
            p, u = cosine*p + sine*z*u, cosine*u + sine*p/z
    return p, u


@lru_cache(maxsize=8)
def unit_quadrature(order):
    nodes, weights = np.polynomial.legendre.leggauss(order)
    return (nodes+1)/2, weights/2


def slot_overlap(offset, profile):
    """Normalized height autocorrelation at separation offset, integrated exactly for a quadratic."""
    span = 1-offset
    nodes, weights = unit_quadrature(3)
    y = span[..., None]*nodes
    def shape(x):
        return 1 + profile*(6*x*(1-x)-1)
    return span*np.sum(weights*shape(y)*shape(y+offset[..., None]), axis=-1)


def slot_impedance(cfg, omega, order=32, polar=False):
    """Baffled rectangular Rayleigh load projected onto the prescribed velocity profile."""
    width = cfg["slot_width_m"]
    height = cfg["outlet_m2"]/width
    t, weights = unit_quadrature(order)
    k = omega/cfg["c_m_s"]
    integral = np.zeros_like(k, complex)
    # Four symmetric quadrants of the separation rectangle. Split each at its diagonal.
    profile = cfg["slot_profile"]
    for swapped, (a, b) in enumerate(((width, height), (height, width))):
        if polar:
            angle = math.atan2(b, a)
            for theta, weight in zip(angle*t, angle*weights):
                reach = a/math.cos(theta)
                radius = reach*t
                overlap = (a-radius*math.cos(theta))*(b-radius*math.sin(theta))
                if profile:
                    x, y = radius*math.cos(theta), radius*math.sin(theta)
                    if swapped:
                        x, y = y, x
                    overlap = (width-x)*height*slot_overlap(y/height, profile)
                kernel = np.exp(-1j*k[:, None]*radius)
                integral += weight*reach*np.sum(kernel*(weights*overlap), axis=1)
        else:
            # x = a*s, y = b*s*t. The Jacobian cancels the 1/r singularity.
            distance = np.hypot(a, b*t)
            if profile:
                # Integrate the weighted moments after removing the singularity.
                s = t[:, None]
                x, y = (s*t, s) if swapped else (s, s*t)
                overlap = (1-x)*slot_overlap(y, profile)
                radial_weights = weights[:, None]*weights*overlap/distance
                radius = s*distance
                term = np.ones_like(k, complex)
                for n in range(16):
                    integral += term*(a*b)**2*np.sum(radial_weights*radius**n)
                    term *= -1j*k/(n+1)
                continue
            term = np.ones_like(k, complex)
            for n in range(16):
                radial = 1/((n+1)*(n+2)) - t/((n+2)*(n+3))
                integral += term*(a*b)**2*np.dot(weights, radial*distance**(n-1))
                term *= -1j*k/(n+1)
    return 2j*omega*cfg["density_kg_m3"]*integral/(math.pi*cfg["outlet_m2"]**2)


def outlet_impedance(cfg, omega):
    """Radiation load in pressure per volume flow."""
    if cfg["slot_width_m"]:
        return slot_impedance(cfg, omega) + cfg["edge_resistance"]*cfg["density_kg_m3"]*cfg["c_m_s"]/cfg["outlet_m2"]
    rho, c = cfg["density_kg_m3"], cfg["c_m_s"]
    area = cfg["outlet_m2"]
    radius = math.sqrt(area/math.pi)
    resistance = cfg["radiation_factor"] * rho * omega**2 / (4*math.pi*c)
    return resistance + 1j*omega*rho*cfg["end_correction_radii"]*radius/area


def line_boundary(cfg, omega, count, independent=False):
    """Inlet pressure and flow for unit outlet flow, integrating toward the driver."""
    rho, c = cfg["density_kg_m3"], cfg["c_m_s"]
    inlet = cfg["inlet_m2"]
    p, u = outlet_impedance(cfg, omega), np.ones_like(omega, complex)
    length = cfg["line_length_m"]
    def area(distance):
        return inlet + (cfg["outlet_m2"]-inlet)*distance/length

    end = length
    for bend in reversed(cfg["bends"]):
        start = bend["start_m"]
        finish = start + math.pi*bend["radius_m"]
        if finish < end:
            p, u = propagate(omega, math.ceil(count*(end-finish)/length), independent, end-finish,
                             area(end), area(finish), rho, c, p, u)
        p, u = propagate(omega, math.ceil(count*(finish-start)/length), independent, finish-start,
                         area(finish), area(start), rho, c, p, u, bend, cfg["bend_resistance"])
        end = start
    if end:
        p, u = propagate(omega, math.ceil(count*end/length), independent, end, area(end), inlet, rho, c, p, u)
    if cfg["entrance_m"]:
        p, u = propagate(omega, count, independent, cfg["entrance_m"],
                         inlet, inlet, rho, c, p, u)
    # A compact plenum stores volume flow in parallel with the line inlet.
    if cfg["plenum_m3"]:
        u = u + 1j * omega * cfg["plenum_m3"] * p / (rho * c**2)
    return p, u


def boundary(cfg, omega, load, count, independent):
    """Return rear pressure and injected flow per unit secondary flow."""
    rho, c = cfg["density_kg_m3"], cfg["c_m_s"]
    volume = cfg["air_m3"]
    if load == "tapered_line":
        return line_boundary(cfg, omega, count, independent)
    if load == "vented":
        area = cfg["duct_area_m2"]
        volume -= area * cfg["duct_length_m"]
        z = 1j * omega * rho * cfg["effective_length_m"] / area
    elif load == "passive_radiator":
        z = (cfg["radiator_loss_N_s_m"] + 1j * omega * cfg["radiator_mass_kg"]
             + 1 / (1j * omega * cfg["radiator_compliance_m_N"])) / cfg["radiator_area_m2"]**2
    else:
        # Sealed case uses unit rear pressure as the boundary amplitude.
        return np.ones_like(omega), 1j * omega * volume / (rho * c**2)
    return z, 1 + 1j * omega * volume * z / (rho * c**2)


def response(cfg, driver, omega, load, count=0, independent=False):
    p, u = boundary(cfg, omega, load, count, independent)
    area, force = driver["Sd"], driver["Bl"]
    ze = driver["Re"] + 1j * omega * driver["Le"]
    zm = driver["Rms"] + 1j * omega * driver["Mms"] + 1 / (1j * omega * driver["Cms"])
    if independent:
        # Solve the coupled electrical, mechanical and volume continuity equations.
        matrix = np.zeros((len(omega), 3, 3), complex)
        matrix[:, 0, 0], matrix[:, 0, 1] = ze, force
        matrix[:, 1, 0], matrix[:, 1, 1], matrix[:, 1, 2] = -force, zm, area*p
        matrix[:, 2, 1], matrix[:, 2, 2] = -2*area, u
        rhs = np.zeros((len(omega), 3, 1), complex)
        rhs[:, 0, 0] = driver["drive"]
        try:
            current, velocity, amplitude = np.linalg.solve(matrix, rhs)[:, :, 0].T
        except np.linalg.LinAlgError as exc:
            raise ValueError("Singular coupled reference") from exc
    else:
        amplitude = 2 * area * force * driver["drive"] / (
            (ze*zm + force**2)*u + 2*area**2*ze*p)
        velocity = u * amplitude / (2 * area)
        current = (driver["drive"] - force*velocity) / ze
    secondary = np.zeros_like(amplitude) if load == "sealed" else amplitude
    front = 2 * area * velocity
    propagation = 1j * omega * cfg["density_kg_m3"] * np.exp(-1j * omega / cfg["c_m_s"]) / (4*math.pi)
    return dict(current_a=current, cone_m_s=velocity, rear_pa=p*amplitude,
                front_m3_s=front, secondary_m3_s=secondary,
                pressure_pa=propagation*(front-secondary))


def compare(a, b, grid, history, label, limit):
    errors = {}
    for key in a:
        if not np.isfinite(a[key]).all() or not np.isfinite(b[key]).all():
            raise ValueError("Nonfinite response")
        scale = max(np.max(abs(a[key])), np.max(abs(b[key])))
        if scale:
            delta = abs(a[key] - b[key]) / scale
            index = int(np.argmax(delta))
            errors[key] = dict(error=float(delta[index]), hz=grid[index])
    history.append(dict(check=label, limit=limit, maxima=errors))
    if any(item["error"] > limit for item in errors.values()):
        raise ValueError("Unconverged " + label)


def rows(cfg, driver, omega, load, values):
    cone = math.sqrt(2) * abs(values["cone_m_s"]) / omega
    radiator = math.sqrt(2) * abs(values["secondary_m3_s"]) / (omega * cfg["radiator_area_m2"])
    ratio = np.maximum(1, cone / driver["Xmax"])
    if load == "passive_radiator":
        ratio = np.maximum(ratio, radiator / driver["Xmax"])
    pressure = values["pressure_pa"]
    if np.any(abs(pressure) == 0):
        raise ValueError("Undefined delay at exact null")
    delay = -np.gradient(np.unwrap(np.angle(pressure)), omega)
    result = []
    for i, hz in enumerate(cfg["grid_hz"]):
        limit = "voltage" if ratio[i] == 1 else "cone"
        if limit == "cone" and load == "passive_radiator" and radiator[i] > cone[i]:
            limit = "radiator"
        row = {key: complex(value[i]) for key, value in values.items()}
        row.update(hz=hz, cone_peak_m=float(cone[i]), limit=limit,
                   max_v_rms=float(driver["drive"]/ratio[i]),
                   max_pa=float(abs(pressure[i])/ratio[i]), delay_s=float(delay[i]),
                   radiator_peak_m=float(radiator[i]) if load == "passive_radiator" else None,
                   vent_m_s=float(abs(values["secondary_m3_s"][i])/cfg["duct_area_m2"])
                   if load == "vented" else None)
        result.append(row)
    return result


def solve(config, history, loads=LOADS):
    if not loads or not set(loads).issubset(LOADS):
        raise ValueError("Unknown loading")
    imported = validate(config)
    driver = imported["si"]
    grid = config["grid_hz"]
    omega = math.tau * np.array(grid)
    results = {}
    with np.errstate(all="raise"):
        for load in loads:
            line = load == "tapered_line"
            previous = None
            for count in config["sections"] if line else [0]:
                values = response(config, driver, omega, load, count)
                if previous is not None:
                    compare(previous, values, grid, history, f"line {count//2} to {count}", 0.001)
                previous = values
            reference = response(config, driver, omega, load, config["reference_steps"], True)
            if line:
                finer = response(config, driver, omega, load, 2*config["reference_steps"], True)
                compare(reference, finer, grid, history, "RK4 512 to 1024", 1e-8)
                reference = finer
            compare(values, reference, grid, history, load + " independent", 0.0001 if line else 1e-10)
            results[load] = rows(config, driver, omega, load, values)
        if len(results) > 1:
            for group in zip(*results.values()):
                common = min(row["max_pa"] for row in group)
                for row in group:
                    row["common_pa"] = common
                    row["common_v_rms"] = driver["drive"] * common / abs(row["pressure_pa"])
    return dict(imported=imported, reference=REFERENCE, convergence=history, loads=results)


def validate_result(config, result):
    validate(config)
    if (result["reference"] != REFERENCE or set(result["loads"]) != set(LOADS)
            or any([row["hz"] for row in rows] != config["grid_hz"]
                   for rows in result["loads"].values())):
        raise ValueError("Invalid cached comparison")


if __name__ == "__main__":
    print(m1.run(Path("runs/m3-comparison"), fixture(), sys.modules[__name__]))
