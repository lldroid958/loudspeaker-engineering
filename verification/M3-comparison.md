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
