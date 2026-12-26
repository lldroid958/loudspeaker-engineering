"""Run the three synthetic volumes and render offline, self-contained SVG plots."""
import json
import math
from pathlib import Path

import m1
import m3_compare as model

VOLUMES = (25, 40, 60)
COLORS = dict(sealed="#1764ad", vented="#b4490e", passive_radiator="#07806c",
              tapered_line="#753eb4")
LABELS = ("Sealed", "Vented", "Passive radiator", "Tapered line")


def current(row, drive):
    return complex(*row["current_a"]) * row["max_v_rms"] / drive


def plot(litres, loads, drive, stroke, size=None):
    heading = f"Dual {size}-inch" if size else "Synthetic bass loading"
    panels = [
        ("Peak excursion at 10 V · mm", range(0, 21, 4), lambda r: 1000*r["cone_peak_m"]),
        ("Limited SPL at 1 m · dB", range(60, 111, 10), lambda r: 20*math.log10(r["max_pa"]/20e-6)),
        ("Voltage per driver · V RMS", range(0, 13, 3), lambda r: r["max_v_rms"]),
        ("Current per driver · A RMS", [0, 0.5, 1, 1.5, 2], lambda r: abs(current(r, drive))),
        ("Real power per driver · W", range(0, 21, 5), lambda r: r["max_v_rms"]*current(r, drive).real),
        ("Group delay including propagation · ms", range(0, 81, 20), lambda r: 1000*r["delay_s"]),
    ]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="1050" viewBox="0 0 1240 1050">',
           '<rect width="1240" height="1050" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#172d43" font-size="16">',
           f'<text x="40" y="42" font-size="28" font-weight="bold">{heading} · {litres} L total air</text>',
           '<text x="40" y="72">Synthetic pair · 10 V RMS ceiling per driver · 4 mm peak stroke · full space</text>']
    for x, color, label in zip((40, 205, 370, 610), COLORS.values(), LABELS):
        svg.append(f'<path d="M{x} 104h32" stroke="{color}" stroke-width="4"/>')
        svg.append(f'<text x="{x+42}" y="110">{label}</text>')
    svg.append('<path d="M820 104h32" stroke="#07806c" stroke-width="3" stroke-dasharray="7 5"/>')
    svg.append('<text x="862" y="110">Radiator stroke</text>')
    for i, (title, ticks, metric) in enumerate(panels):
        left, top = 78 + 610*(i % 2), 166 + 292*(i // 2)
        width, height = 510, 208
        low, high = ticks[0], ticks[-1]

        def y(value):
            if not low <= value <= high:
                raise ValueError(f"Out of plot bounds: {title} {value}")
            return top + height*(high-value)/(high-low)

        svg.append(f'<text x="{left}" y="{top-17}" font-size="18" font-weight="bold">{title}</text>')
        for tick in ticks:
            level = y(tick)
            svg.append(f'<path d="M{left} {level}h{width}" stroke="#ced9e3"/>')
            svg.append(f'<text x="{left-12}" y="{level+5}" text-anchor="end">{tick}</text>')
        for hz in range(20, 121, 20):
            x = left + width*(hz-20)/100
            svg.append(f'<path d="M{x} {top}v{height}" stroke="#e3eaf0"/>')
            svg.append(f'<text x="{x}" y="{top+height+23}" text-anchor="middle">{hz}</text>')
        if i == 0:
            svg.append(f'<path d="M{left} {y(stroke*1000)}h{width}" stroke="#405060" stroke-dasharray="3 4"/>')
        for load, color in COLORS.items():
            curves = [(metric, "none")]
            if i == 0 and load == "passive_radiator":
                curves.append((lambda r: 1000*r["radiator_peak_m"], "7 5"))
            for measure, dash in curves:
                points = " ".join(f'{left + width*(r["hz"]-20)/100:.2f},{y(measure(r)):.2f}'
                                  for r in loads[load])
                svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
                           f'stroke-width="2.6" stroke-dasharray="{dash}"/>')
    svg.append('<text x="40" y="1020">Frequency in Hz · Electrical demand at the per-frequency limited output · Dotted line marks the stroke limit</text>')
    return "\n".join(svg + ["</g></svg>"]).encode()


def run(root):
    runs = {}
    for litres in VOLUMES:
        config = model.fixture(litres)
        path = m1.run(root, config, model)
        manifest = json.loads(path.read_bytes())
        raw = path.with_name("raw.json").read_bytes()
        if m1.digest(raw) != manifest["output_sha256"]["raw.json"]:
            raise ValueError("Raw trace checksum mismatch")
        result = json.loads(raw)
        driver = result["imported"]["si"]
        chart = plot(litres, result["loads"], driver["drive"], driver["Xmax"])
        path.with_name("comparison.svg").write_bytes(chart)
        runs[str(litres)] = dict(run_id=manifest["run_id"], manifest_sha256=m1.digest(path.read_bytes()),
                                chart_sha256=m1.digest(chart))
    index = root / (runs["40"]["run_id"] + "-sweep.json")
    index.write_bytes(m1.encode(dict(runs=runs, plotter_sha256=m1.digest(Path(__file__).read_bytes()))))
    return index


if __name__ == "__main__":
    print(run(Path("runs/m3-comparison")))
