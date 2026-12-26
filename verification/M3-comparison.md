# M3 synthetic loading comparison

Run `python verification/m3_compare.py` with NumPy 2.5.5. The manifest and raw complex traces go under ignored `runs/m3-comparison`. The cache includes the NumPy version and M2 source hash. See [architecture](../docs/02-system-architecture.md), [acoustic conventions](../docs/03-acoustic-theory.md) and [tuning checks](m3.py).

## Common assumptions

Two identical in-phase M2 synthetic drivers each receive up to 10 V RMS. Each has 150 cm² effective area and 4 mm one-way peak stroke. The passive radiator also has a 4 mm limit. The 401 bins span 20–120 Hz at 0.25 Hz spacing. Inputs are exact by construction. Physical uncertainties are unknown.

All cases use 40 L of enclosed air including ducts. Driver, radiator, electronics and structural displacement are outside this budget. Gross size and fit remain open.

- Sealed uses 40 L of compliance.
- Vented uses 39 L of compliance and 1 L of duct. The 40 cm² duct is 0.25 m long with 0.30 m effective length including assumed end corrections. The lumped inertance approximation gives a Helmholtz frequency of about 31.9 Hz.
- Passive radiator uses 40 L with a 250 cm² piston, 0.31 kg moving mass, 0.001 m/N compliance and 2 N s/m mechanical resistance.
- Tapered line uses 1.6 m of line tapering linearly from 350 to 150 cm². The integrated air volume is 40 L. The open end has zero pressure.

The model sums the two front flows and subtracts the rear outlet flow with a shared 1 m full-space monopole propagation factor. The reference is the simultaneous terminal voltage at time zero. Group delay includes propagation and uses the derivative of unwrapped pressure phase. The model omits radiation feedback, source spacing, stuffing, wall and vent losses, turbulence, thermal limits, amplifier current limits and nonlinearities. The lumped vent approximation becomes less reliable toward the upper end of the grid.

## Predictions

Each cell gives SPL in dB at 10 V followed by SPL at the allowed voltage. The first value can exceed stroke limits. The second scales the entire complex response by the smallest allowable voltage fraction. The raw rows include the active constraint, per-driver current, stroke, delay and the voltage for equal output. Equal output uses the lowest allowed pressure across the four cases at each bin.

| Loading | 33 Hz | 40 Hz | 63 Hz | 100 Hz |
|---|---:|---:|---:|---:|
| Sealed | 86.47 / 84.82 | 89.86 / 88.16 | 96.62 / 96.05 | 99.13 / 99.13 |
| Vented | 92.47 / 92.47 | 94.00 / 94.00 | 98.90 / 98.63 | 100.21 / 100.21 |
| Passive radiator | 87.47 / 86.53 | 90.56 / 89.26 | 97.00 / 96.47 | 99.31 / 99.31 |
| Tapered line | 90.84 / 87.59 | 93.97 / 93.97 | 102.12 / 102.12 | 102.85 / 102.85 |

At 33 Hz the common 84.82 dB requires 8.27, 4.14, 7.37 and 5.00 V RMS per driver in table order. At 10 V the vent reaches 19.48 m/s RMS somewhere on the grid and the radiator reaches 4.63 mm peak. These are linear predictions. Clean output and hardware acceptance require measurements.

## Numerical checks

The independent coupled matrix solve agrees with the eliminated equations within 7 × 10⁻¹⁶ for lumped cases. The tapered line uses midpoint sections and an independent fourth-order Runge–Kutta integration of momentum and continuity. Each error is the maximum absolute complex difference divided by the larger peak magnitude of that quantity across the grid. The manifest records the worst frequency per quantity.

| Check | Maximum error | Fixture limit |
|---|---:|---:|
| 32 to 64 sections | 2.63 × 10⁻⁴ | 0.001 |
| 64 to 128 | 6.57 × 10⁻⁵ | 0.001 |
| 128 to 256 | 1.64 × 10⁻⁵ | 0.001 |
| RK4 512 to 1024 steps | 2.14 × 10⁻¹¹ | 10⁻⁸ |
| 256 sections versus RK4 1024 | 5.48 × 10⁻⁶ | 10⁻⁴ |

These new numerical checks use the M1 scalar budget for section refinement and a tenfold tighter independent comparison. The reference integration and lumped algebra use tighter limits to keep their numerical error small relative to the section error. The M2 independent holdout remains pending.

## Three-volume sweep

Run `python verification/m3_sweep.py` offline. The printed sweep index links each volume to its run ID and checksums. Each run folder contains `comparison.svg`, `manifest.json` and `raw.json`. The plots use common axes across volumes. Excursion shows the 10 V screen. Voltage, current and real power per driver use the pointwise limited drive, with power calculated as RMS voltage times the in-phase current. Group delay includes the 1 m flight time.

The 25, 40 and 60 L cases keep the same drivers, vent, radiator and line length. The vent consumes 1 L, leaving 24, 39 and 59 L for the cavity. The line scales both end areas by 0.625, 1 and 1.5 to preserve the taper ratio. The 25 L inlet is 218.75 cm², smaller than the combined 300 cm² piston area. A physical transition and its volume would need to be checked in CAD. The model injects flow at the inlet and assumes no transition volume.

Each frequency cell gives limited SPL in dB and the active limit, V for voltage or C for cone stroke. The last column gives the largest one-way peak stroke at 10 V across the entire sweep, including the passive radiator.

| Air | Loading | 33 Hz | 40 Hz | 63 Hz | 100 Hz | Worst stroke at 10 V |
|---|---|---:|---:|---:|---:|---|
| 25 L | Sealed | 84.6 V | 88.2 C | 96.1 C | 99.7 V | 4.11 mm at 52.75 Hz |
| 25 L | Vented | 89.9 V | 92.1 V | 98.7 V | 101.6 V | 11.47 mm at 22.5 Hz |
| 25 L | Passive radiator | 85.8 V | 89.0 V | 96.6 V | 100.0 V | 6.44 mm at 20 Hz, radiator |
| 25 L | Tapered line | 87.0 V | 89.8 V | 99.2 V | 103.1 V | 12.36 mm at 20.75 Hz |
| 40 L | Sealed | 84.8 C | 88.2 C | 96.1 C | 99.1 V | 4.86 mm at 39.25 Hz |
| 40 L | Vented | 92.5 V | 94.0 V | 98.6 C | 100.2 V | 12.33 mm at 21.5 Hz |
| 40 L | Passive radiator | 86.5 C | 89.3 C | 96.5 C | 99.3 V | 4.69 mm at 45.5 Hz |
| 40 L | Tapered line | 87.6 C | 94.0 V | 102.1 V | 102.8 V | 10.87 mm at 23.25 Hz |
| 60 L | Sealed | 84.8 C | 88.2 C | 96.1 C | 98.8 V | 5.52 mm at 29 Hz |
| 60 L | Vented | 92.5 V | 92.9 C | 97.7 C | 99.4 V | 13.52 mm at 20 Hz |
| 60 L | Passive radiator | 85.9 C | 88.9 C | 96.3 C | 98.9 V | 5.33 mm at 36.75 Hz |
| 60 L | Tapered line | 87.6 C | 97.5 V | 103.6 V | 102.7 V | 9.90 mm at 25 Hz |

All 12 cases satisfy the modeled volume, voltage and stroke constraints with frequency-dependent drive. None can sustain 10 V across the entire grid. The 60 L vented case requires the lowest drive ceiling at 20 Hz, about 2.96 V per driver. The sweep establishes neither physical fit nor safe broadband operation.

| Air | 32 → 64 | 64 → 128 | 128 → 256 | 256 versus RK4 1024 |
|---|---:|---:|---:|---:|
| 25 L | 2.11e-4 | 5.29e-5 | 1.32e-5 | 4.40e-6 |
| 40 L | 2.63e-4 | 6.57e-5 | 1.64e-5 | 5.48e-6 |
| 60 L | 3.64e-4 | 9.09e-5 | 2.27e-5 | 7.58e-6 |

The largest normalized complex error for the lumped cases was 7.90e-16. The RK4 step-doubling difference stayed below 2.62e-11. All cases passed the original numerical gates above. These checks cover the complex responses on the specified grid. Group delay uses the same 0.25 Hz spacing throughout.
