# 03 · Acoustic conventions and analytic checks

Use SI internally. Convert litres, millimetres and square centimetres only at import. Store measured temperature and humidity. For synthetic air use c = 343 m/s and density = 1.20 kg/m³. Record deviations. Use RMS complex amplitudes with exp(+jωt), ω = 2πf and outward propagation exp(-jkr). SPL = 20 log10(|p| / 20 µPa). Label peak excursion separately.

Set the baffle origin on the design axis, +x to listener right, +y up, +z toward listener. Positive azimuth turns toward +x. Keep one acoustic time reference through all driver measurements.

## Independent reference cases

1. **Sealed box.** For a lossless rigid enclosure with negligible series resistance, Fc = Fs sqrt(1 + Vas / Vb) and Qtc = Qts sqrt(1 + Vas / Vb). For one driver with Fs = 30 Hz, Vas = 30 L, Vb = 10 L and Qts = 0.35, expect 60 Hz and 0.70. Do not equate Fc and the -3 dB point in general.
2. **Vent.** Check the low-frequency Helmholtz limit Fb = c sqrt(S / (Vb Leff)) / (2π). Use effective length including end corrections. Track particle velocity as volume flow divided by area. Confirm losses and noise on hardware.
3. **Line.** A uniform lossless closed-open 2 m tube has a 42.875 Hz fundamental and odd harmonics. Cascade pressure and volume-flow matrices. Check a uniform line against its split equivalent before adding taper, stuffing, bends and radiation impedance.
4. **Radiation.** A far-field baffled circular piston has normalized amplitude 2 J1(u)/u with u = ka sinθ and limit 1 at zero. Use an infinite baffle reference only with matching boundaries. For exterior finite meshes also test a pulsating sphere.
5. **Summation.** Sum complex pressures before converting to dB. Two equal coherent in-phase pressures give +6.0206 dB. Reversing one cancels them. A 48-sample delay at 96 kHz gives 180° at 1 kHz.

A linear model estimates response and required displacement. It cannot establish harmonic distortion, turbulence or thermal headroom from small-signal parameters alone.

## Transmission line reference

For a lossless uniform tube of length L (m) and area S (m²), let k = ω/c and Zc = ρc/S. With volume flow positive toward the mouth, a pressure-release termination gives input impedance Zin = j Zc tan(kL) in Pa·s/m³. The closed-open modes occur at (2n + 1)c/(4L) for integers n ≥ 0. Compare complex impedance away from poles and locate resonances separately. The first mode alone does not determine the system's lower band edge.

Use this independent solution to check the [section model](08-transmission-line-design.md) before fitting losses or adding a radiation load.
