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

## Dual 6.5 and 8 inch comparison

Run `python verification/m3_pairs.py` offline. The index under `runs/m3-pairs` identifies six manifest, raw trace and SVG sets. The adjacent CSV lists 96 reporting points with active constraints, limited SPL, current, voltage, delay, fit and worst drive ceiling over the full grid. The raw traces retain equal-output voltages within each four-loading group. All curves include layout conflicts for diagnostic use.

The nominal 6.5 inch pair uses the existing 150 cm² fixture. The nominal 8 inch pair uses 220 cm² per driver, 35 g moving mass, 0.35 mm/N compliance, 2.2 N s/m resistance, 9.5 T m force factor and 0.7 mH inductance. Its free-air resonance follows from mass and compliance. Both use 6 Ω, 10 V RMS per driver and 4 mm peak stroke for each moving element. These are assumed synthetic parameters with zero numerical input uncertainty. The same vent, radiator and line geometry apply to both sizes. No retuning or product selection was performed.

### Layout screen

The [synthetic dimensions](../designs/reference-monitor-01/m3-layout.json) define a vertical pair with 20 mm edge and inter-frame gaps. Internal width and height are 215 × 410 mm or 255 × 490 mm. Depth follows from air volume plus solid displacement for the pair, structure, vent wall and radiator as applicable. Electronics are external. The 1 L duct air is already included in the net budget. The rear vent is aligned behind one driver and needs one bore diameter of free space beyond its inner end in addition to the 20 mm rear clearance. The opposing radiator needs its frame width plus both edge margins, its depth and stroke clearance.

The line screen assumes direct feed into a straight rectangular inlet. The minimum opening is the cutout diameter times the sum of the cutout diameter and driver centre spacing. This is a necessary area check only. A transition, plenum or folded path needs separate geometry and acoustic verification. Line exterior dimensions remain unknown. The gross internal volume estimate includes solid allowances but does not establish how they fit the taper.

| Pair | Volume | Sealed | Vented | Passive radiator | Tapered line |
|---|---:|---|---|---|---|
| 6.5 | 25 L | Conditional | Depth short 119 mm | Width short 30 mm | Inlet short 274 cm² |
| 6.5 | 40 L | Conditional | Conditional | Width short 30 mm | Inlet short 143 cm² |
| 6.5 | 60 L | Conditional | Conditional | Width short 30 mm | Conditional |
| 8 | 25 L | Conditional | Depth short 223 mm | Conditional | Inlet short 558 cm² |
| 8 | 40 L | Conditional | Depth short 103 mm | Conditional | Inlet short 427 cm² |
| 8 | 60 L | Conditional | Conditional | Conditional | Inlet short 252 cm² |

The 11 conflicts apply to this layout. The remaining 13 pass the listed checks subject to CAD verification of mounting, panel structure, tolerances, transitions and actual displacement. No desk envelope or real chassis drawings were specified.

### Electrical and stroke constraints

The preceding three-volume table covers the 6.5 inch pair. The following table uses the same limited SPL and V/C convention for the 8 inch pair. The last column gives the minimum allowed voltage over the entire grid and the limiting element. A voltage ceiling throughout the band is marked V.

| Air | Loading | 33 Hz | 40 Hz | 63 Hz | 100 Hz | Minimum ceiling per driver |
|---|---|---:|---:|---:|---:|---|
| 25 L | Sealed | 85.3 V | 88.8 V | 96.8 V | 100.9 V | 10 V throughout |
| 25 L | Vented | 88.6 V | 91.4 V | 99.0 V | 102.8 V | 3.98 V at 20 Hz, cone |
| 25 L | Passive radiator | 86.2 V | 89.5 V | 97.3 V | 101.2 V | 6.53 V at 20 Hz, radiator |
| 25 L | Tapered line | 85.7 V | 88.9 V | 99.1 V | 104.1 V | 3.87 V at 20 Hz, cone |
| 40 L | Sealed | 87.5 V | 90.9 V | 97.6 V | 100.2 V | 10 V throughout |
| 40 L | Vented | 92.0 V | 94.2 V | 99.7 V | 101.3 V | 3.87 V at 20 Hz, cone |
| 40 L | Passive radiator | 88.4 V | 91.5 V | 97.9 V | 100.4 V | 8.25 V at 20 Hz, radiator |
| 40 L | Tapered line | 89.6 V | 93.0 V | 102.4 V | 103.8 V | 4.14 V at 20 Hz, cone |
| 60 L | Sealed | 88.1 C | 91.5 C | 97.7 V | 99.8 V | 9.10 V at 22.5 Hz, cone |
| 60 L | Vented | 93.1 V | 95.0 V | 99.3 V | 100.5 V | 4.31 V at 20 Hz, cone |
| 60 L | Passive radiator | 89.2 C | 92.2 C | 97.9 V | 99.9 V | 9.59 V at 35.5 Hz, cone |
| 60 L | Tapered line | 90.9 C | 96.5 V | 104.3 V | 103.6 V | 4.54 V at 20 Hz, cone |

The 8 inch line cases show 128 to 256 section changes of 1.36e-5, 1.53e-5 and 1.93e-5 in ascending volume order. Their independent RK4 differences are 4.53e-6, 5.10e-6 and 6.45e-6. All six groups passed the original checks. Current and power are demands only. Amplifier, thermal and vent noise limits remain unknown. M2 independent holdout and hardware acceptance remain pending.

## Alternative layouts for the eleven conflicts

Run `python verification/m3_alternatives.py` offline. One manifest covers all eleven cases. The adjacent raw JSON includes the original fit, revised envelope, air volumes, complex traces, limits and convergence history. The [alternative assumptions](../designs/reference-monitor-01/m3-alternatives.json) use the same synthetic driver parameters, 10 V RMS per driver, 4 mm peak stroke and net air budgets as the original screen.

- **Vents** start flush at the inner rear wall. The 250 mm duct spans the 18 mm panel and projects 232 mm behind it. The cabinet contains 24 or 39 L of cavity air and the duct contains 1 L. The duct wall is outside the cavity. All three meet the internal clearance test. Allow 303.4 mm behind the cabinet including one free bore diameter. The original 300 mm effective length is assumed. Real end corrections and outlet proximity need verification.
- **Radiators** use a 245 mm internal width for the 205 mm flange and two 20 mm margins. Depth is recalculated with the same displacement and net air volume. All three clear the opposing woofer and stroke allowance. Vent and radiator predictions retain the same lumped acoustic inputs, so the revised packaging gives identical responses in this model.
- **Lines** use the full internal baffle area as the rectangular entrance. The physical entrance depth is the driver depth plus 20 mm, giving 110 or 130 mm. Subtracting the driver and structural displacement leaves 7.2965 or 12.8435 L of entrance air. The model represents this as an equivalent uniform length at full area. The remaining air sets the length of a constant-width, linearly decreasing height taper to the original outlet area. Both cutouts fit the entrance. Each segment is propagated independently with an ideal pressure node at the outlet. The equivalent entrance neglects local scattering and actual obstructions.

| Pair | Air | Loading | Envelope W × H × D, mm | Minimum drive ceiling per driver |
|---|---:|---|---|---|
| 6.5 | 25 L | Vented | 251 × 446 × 567 | 3.49 V at 22.5 Hz, cone |
| 6.5 | 25 L | Passive radiator | 281 × 446 × 315 | 6.21 V at 20 Hz, radiator |
| 6.5 | 40 L | Passive radiator | 281 × 446 × 464 | 8.52 V at 45.5 Hz, cone |
| 6.5 | 60 L | Passive radiator | 281 × 446 × 663 | 7.50 V at 36.75 Hz, cone |
| 8 | 25 L | Vented | 291 × 526 × 487 | 3.98 V at 20 Hz, cone |
| 8 | 40 L | Vented | 291 × 526 × 607 | 3.87 V at 20 Hz, cone |
| 6.5 | 25 L | Tapered line | 251 × 446 × 509 | 4.86 V at 20 Hz, cone |
| 6.5 | 40 L | Tapered line | 251 × 446 × 780 | 4.77 V at 20 Hz, cone |
| 8 | 25 L | Tapered line | 291 × 526 × 347 | 5.57 V at 20 Hz, cone |
| 8 | 40 L | Tapered line | 291 × 526 × 554 | 5.48 V at 20 Hz, cone |
| 8 | 60 L | Tapered line | 291 × 526 × 806 | 5.40 V at 20 Hz, cone |

All eleven clear the modeled constraints. Envelope depths include the vent projection but exclude external free space. These are conditional results. Desk clearance, mounting hardware, tolerances, detailed structural displacement, radiation, thermal limits and noise remain open. No minimum SPL was imposed.

### Changed line predictions

| Pair | Air | Taper length, mm | 33 Hz before → after, dB | 40 Hz after | 63 Hz after | 100 Hz after |
|---|---:|---:|---:|---:|---:|---:|
| 6.5 | 25 L | 363 | 87.0 → 63.7 | 70.7 | 87.6 | 100.8 |
| 6.5 | 40 L | 634 | 87.6 → 71.4 | 78.9 | 97.3 | 111.6 |
| 8 | 25 L | 181 | 85.7 → 59.5 | 66.3 | 80.1 | 91.0 |
| 8 | 40 L | 388 | 89.6 → 68.5 | 75.6 | 90.2 | 105.5 |
| 8 | 60 L | 640 | 90.9 → 75.3 | 82.9 | 99.4 | 111.5 |

The shorter paths increase low-frequency cancellation between front and outlet flows. The original 32 to 64 section comparison failed the 0.001 gate for all five lines, with errors from 0.00274 to 0.00719. Refining each segment to 256, 512, 1024 and 2048 sections kept the same thresholds. The largest normalized complex change was 1.14e-4 for 256 to 512 and 7.10e-6 for 1024 to 2048. Independent RK4 step doubling from 512 to 1024 differed by at most 3.99e-10. The final cascade differed from RK4 by at most 2.37e-6. The six lumped cases agreed with the independent matrix solve within 7.90e-16.

## Plenum-fed alternatives for five tapered lines

Run `python verification/m3_plenum.py` offline. One manifest and raw trace file under `runs/m3-plenum` contain all five original direct-feed cases and ten alternatives. The [layout assumptions](../designs/reference-monitor-01/m3-plenum.json) use straight ducts. The original lines failed the direct opening check and serve as acoustic references. The plenum lets both woofers feed a smaller centered throat. No folds or bend corrections were used.

The plenum occupies the full baffle width and height. Its depth is the driver depth plus 20 mm, leaving exactly the minimum rear clearance. Net chamber air is 7.2965 L for the 6.5 inch pair and 12.8435 L for the 8 inch pair after driver and structural displacement. The balance of each 25, 40 or 60 L budget feeds a linear taper of constant width. The duct starts at the inner rear face and includes the rear panel thickness. The two alternatives scale either both end areas or the path length by the fraction of net air remaining after the chamber. The chamber stores flow in parallel with the duct, adding jωVp/(ρc²) to the inlet volume flow for chamber pressure p and air volume V. This compact approximation omits throat inertance, chamber modes, loss and outlet radiation feedback.

All ten layouts pass the modeled opening and clearance checks conditionally. The original 1.6 m path requires an exterior depth of 1,728 mm for the 6.5 inch pair and 1,748 mm for the 8 inch pair. External width and height are 251 × 446 mm and 291 × 526 mm respectively. The shorter variants reduce depth as shown. Outlet dimensions, acoustic loss, supports, actual basket clearance and desk fit need verification. The narrowest outlet is 17.9 mm high for the 25 L, 8 inch fixed-length case.

| Pair | Air | Original SPL | 1.6 m path SPL | Change | Fixed areas SPL | Change | Shorter path | Shorter exterior depth |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 6.5 | 25 L | 87.04 | 87.10 | +0.06 | 84.53 | −2.51 | 1.133 m | 1,261 mm |
| 6.5 | 40 L | 87.59 | 91.65 | +4.06 | 85.88 | −1.71 | 1.308 m | 1,436 mm |
| 8 | 25 L | 85.74 | 86.21 | +0.47 | 84.05 | −1.69 | 0.778 m | 926 mm |
| 8 | 40 L | 89.64 | 90.43 | +0.79 | 87.44 | −2.20 | 1.086 m | 1,234 mm |
| 8 | 60 L | 90.92 | 94.13 | +3.21 | 88.85 | −2.07 | 1.258 m | 1,406 mm |

All levels and differences are dB at 33 Hz, 1 m full space, with 10 V RMS per driver and 4 mm peak excursion ceilings. Differences use unrounded predictions. At 33 Hz every fixed-length case reached the voltage ceiling. Every fixed-area case was cone-limited. The 6.5 inch 40 L and 8 inch 60 L originals were also cone-limited. This comparison uses the original direct-feed predictions as the baseline.

The full 401-bin sweep passed all original numerical gates. Across the fifteen runs, the largest normalized complex changes were 7.14e-4, 1.79e-4 and 4.46e-5 for successive section doublings from 32 to 256. The largest independent RK4 step-doubling difference was 3.98e-10 and the largest cascade versus RK4 difference was 1.49e-5. A separate pointwise pressure and flow balance test for the 25 L, 8 inch fixed-length case required 4096 sections to meet 1e-4 relative tolerance near nulls. The 256-section results use the original peak-normalized convergence criterion. M2 holdout and hardware acceptance remain pending.

## Folded 1.6 m plenum-fed lines

Run `python verification/m3_folded.py` offline. The manifest and raw complex traces under `runs/m3-folded` cover each straight fixed-length plenum and its folded equivalent. The [fold geometry](../designs/reference-monitor-01/m3-folded.json) keeps the original chamber, inlet and outlet areas, taper and 1.6 m centerline. Driver limits remain 10 V RMS per driver and 4 mm one-way peak stroke. The rear-facing outlet retains the same ideal pressure boundary.

Three horizontal legs run back, forward and back again. Two vertical-plane semicircles have 115 mm center radius. The first and last legs are each 369.14 mm and the middle leg is 139.14 mm. Each arc is 361.28 mm. The first inlet is shifted toward the top of the plenum with a 20 mm edge margin. The width is constant and height tapers linearly with distance along the path. Integrating the area separately over all five segments and adding the chamber gives the original net air volume. The symmetric annular cross section preserves volume per centerline length. The duct walls are outside the air budget.

The fit screen checks the throat, return radii, parallel-run gaps, forward return against the plenum and rear return against the outlet plane. It reserves 18 mm walls and 10 mm free spacing. The smallest additional margin is 13.2 mm at the forward return in the 8 inch 60 L layout. All five pass conditionally. The bounding envelope includes the duct walls but excludes supports, external outlet clearance and any outer cover. Basket clearance is still exactly the assumed 20 mm. Desk fit, structural support and manufacturing tolerances need verification.

| Pair | Air | Straight W × H × D, mm | Folded W × H × D, mm | Straight 33 Hz SPL | Folded 33 Hz SPL | Change |
|---|---:|---|---|---:|---:|---:|
| 6.5 | 25 L | 251 × 446 × 1728 | 251 × 577 × 727 | 87.098 | 87.120 | +0.022 |
| 6.5 | 40 L | 251 × 446 × 1728 | 251 × 628 × 727 | 91.651 | 91.720 | +0.069 |
| 8 | 25 L | 291 × 526 × 1748 | 291 × 551 × 747 | 86.211 | 86.215 | +0.004 |
| 8 | 40 L | 291 × 526 × 1748 | 291 × 595 × 747 | 90.430 | 90.464 | +0.033 |
| 8 | 60 L | 291 × 526 × 1748 | 291 × 653 × 747 | 94.130 | 94.174 | +0.044 |

All levels and changes are dB at 1 m full space. The voltage ceiling is active at 33 Hz in all ten cases. The extra digits show numerical differences only. The depth reduction is 1,001 mm in every case, with 25–182 mm of added height.

The lossless bend approximation assumes uniform pressure across each section and angular flow proportional to inverse radius. For width w, local height h and center radius R, integrating that velocity profile gives inertance per centerline length ρ/[wR ln((R+h/2)/(R−h/2))]. Compliance per length remains wh/(ρc²). With the curvature correction disabled, the five-piece path agrees with the straight duct in the independent split test. The compact source model omits bend losses, scattering, transverse modes, position-dependent radiation and changes in throat loading. The small predicted differences do not establish a hardware gain.

All 401 bins passed the original convergence gates. The folded cascade uses nominal 32, 64, 128 and 256 sections apportioned by segment length and rounded up. Across the ten runs the largest normalized complex change from 128 to 256 was 4.46e-5. The independent RK4 512 to 1024 change was at most 3.98e-10 and the final cascade versus RK4 difference was at most 1.49e-5. M2 holdout and hardware acceptance remain pending.

## Bend losses and outlet radiation sensitivity

Run `python verification/m3_sensitivity.py` offline. The manifest and raw traces under `runs/m3-sensitivity` cover 60 sweeps on the original 401-bin grid. The five 1.6 m lines retain the same net air volumes, plenums, tapers, 10 V RMS per driver and 4 mm peak stroke. All 60 scenarios reached the voltage ceiling at 33 Hz.

The [synthetic scenarios](../designs/reference-monitor-01/m3-sensitivity.json) bracket behavior with assumed parameters. At each bend the distributed series resistance is βρc/(LS), where L is the individual bend length and S is local area. The dimensionless β values 0, 0.02 and 0.08 give zero, smaller and larger linear losses relative to local characteristic impedance. The physical coefficients and their dependence on drive level remain unknown.

For outlet area S, equivalent radius a = √(S/π) and wavenumber k, the normalized load ZS/(ρc) is F(ka)²/4 + jEka. The ideal outlet uses F = E = 0. The full-space proxy uses F = 1 and E = 0.6. The half-space proxy uses F = 2 and E = 0.85. The model rejects ka above 0.25. These changes affect terminal impedance only. The common 1 m full-space pressure calculation retains the original coherent front and outlet sum and timing. The circular approximation omits actual slot aspect ratio, mutual radiation, cabinet diffraction, nonlinear bend losses and turbulence.

Each cell gives limited SPL in dB followed by group delay in ms at 33 Hz. Delay includes propagation and comes from the phase derivative of summed pressure. Each row uses the same outlet impedance for straight and folded cases.

| Pair | Air | Outlet | Straight | Folded β = 0 | Folded β = 0.02 | Folded β = 0.08 |
|---|---:|---|---:|---:|---:|---:|
| 6.5 | 25 L | Ideal | 87.10 / 8.72 | 87.12 / 8.77 | 86.90 / 8.93 | 86.24 / 9.10 |
| 6.5 | 25 L | Full | 87.09 / 8.55 | 87.12 / 8.59 | 86.91 / 8.76 | 86.30 / 8.96 |
| 6.5 | 25 L | Half | 87.09 / 8.48 | 87.11 / 8.53 | 86.92 / 8.69 | 86.32 / 8.91 |
| 6.5 | 40 L | Ideal | 91.65 / 15.35 | 91.72 / 15.83 | 91.22 / 15.50 | 89.88 / 14.26 |
| 6.5 | 40 L | Full | 91.67 / 14.65 | 91.75 / 15.10 | 91.30 / 14.91 | 90.08 / 13.98 |
| 6.5 | 40 L | Half | 91.66 / 14.37 | 91.75 / 14.80 | 91.32 / 14.66 | 90.14 / 13.86 |
| 8 | 25 L | Ideal | 86.21 / 6.63 | 86.21 / 6.64 | 86.12 / 6.73 | 85.80 / 6.91 |
| 8 | 25 L | Full | 86.22 / 6.60 | 86.22 / 6.61 | 86.13 / 6.70 | 85.83 / 6.87 |
| 8 | 25 L | Half | 86.22 / 6.59 | 86.22 / 6.59 | 86.13 / 6.69 | 85.84 / 6.86 |
| 8 | 40 L | Ideal | 90.43 / 10.21 | 90.46 / 10.31 | 90.20 / 10.37 | 89.42 / 10.27 |
| 8 | 40 L | Full | 90.43 / 9.98 | 90.46 / 10.07 | 90.22 / 10.15 | 89.51 / 10.13 |
| 8 | 40 L | Half | 90.42 / 9.89 | 90.46 / 9.97 | 90.23 / 10.07 | 89.54 / 10.07 |
| 8 | 60 L | Ideal | 94.13 / 16.35 | 94.17 / 16.90 | 93.64 / 16.35 | 92.23 / 14.69 |
| 8 | 60 L | Full | 94.21 / 15.72 | 94.29 / 16.29 | 93.81 / 15.90 | 92.52 / 14.58 |
| 8 | 60 L | Half | 94.22 / 15.45 | 94.31 / 16.01 | 93.86 / 15.68 | 92.62 / 14.51 |

Relative to the matched straight lines, β = 0.02 reduced output by 0.09–0.49 dB and changed delay by +0.004 to +0.289 ms. At β = 0.08 output fell by 0.38–1.90 dB and delay changed by −1.65 to +0.43 ms. Holding geometry and resistance constant, replacing the ideal outlet with either radiation proxy changed output by −0.01 to +0.39 dB and shortened delay by 0.03–1.03 ms.

The largest normalized complex change from 128 to 256 sections was 4.51e-5. RK4 step doubling changed the response by at most 3.98e-10 and the final cascade differed from RK4 by at most 1.50e-5. Delay checks compare the 0.25 Hz grid derivative to independent RK4 central differences with 0.025 and 0.0025 Hz offsets. The new delay gates allow 0.1 ms grid error and 0.001 ms between fine estimates to resolve sub-millisecond changes. The largest fine-step difference was 0.000028 ms. The table uses the finest estimate. Hardware acceptance and the M2 independent holdout remain pending.

## Rectangular slot radiation

Run `python verification/m3_slot.py` offline. The manifest and raw complex traces under `runs/m3-slot` cover five folded lines, three bend resistances and two matched outlet models. The comparison uses the preceding half-space circular approximation (F = 2, E = 0.85) and a uniformly moving rectangular aperture in an infinite rigid baffle. Both use the same 1.6 m line, chamber, air volume, slot area, 10 V RMS ceiling per driver and 4 mm peak stroke. Only the terminal impedance changes. The shared 1 m full-space source sum and timing reference are retained.

The aperture average of the Rayleigh integral gives pressure per unit volume flow. For width w, height h and area S, integrate (w − x)(h − y) exp(−jkr)/r over positive separations up to w and h, with r = hypot(x,y). Multiply by 2jρω/(πS²) for all four quadrants. Splitting at the diagonal cancels the singularity in transformed coordinates. The calculation integrates 16 exponential terms radially and uses Gauss quadrature for the other coordinate. The model requires k times the aperture diagonal ≤ 1. An independent polar integration uses the full complex exponential.

At 33 Hz every pair reached the voltage ceiling. Each cell compares circle → slot. Group delay includes flight time. Velocity is the magnitude of complex RMS volume flow divided by area at the allowed voltage. The raw traces store this complex velocity and outlet impedance at every bin.

| Pair | Air | Slot mm | β | SPL dB | Delay ms | Velocity m/s RMS |
|---|---:|---|---:|---:|---:|---:|
| 6.5 | 25 L | 215 × 30.9 | 0 | 87.112 → 87.113 | 8.526 → 8.573 | 3.581 → 3.614 |
| 6.5 | 25 L | 215 × 30.9 | 0.02 | 86.918 → 86.914 | 8.691 → 8.737 | 3.499 → 3.530 |
| 6.5 | 25 L | 215 × 30.9 | 0.08 | 86.325 → 86.309 | 8.911 → 8.948 | 3.236 → 3.259 |
| 6.5 | 40 L | 215 × 57.0 | 0 | 91.747 → 91.746 | 14.797 → 14.905 | 3.965 → 3.993 |
| 6.5 | 40 L | 215 × 57.0 | 0.02 | 91.322 → 91.313 | 14.656 → 14.747 | 3.773 → 3.796 |
| 6.5 | 40 L | 215 × 57.0 | 0.08 | 90.140 → 90.114 | 13.858 → 13.903 | 3.261 → 3.274 |
| 8 | 25 L | 255 × 17.9 | 0 | 86.224 → 86.221 | 6.594 → 6.608 | 2.995 → 3.026 |
| 8 | 25 L | 255 × 17.9 | 0.02 | 86.133 → 86.127 | 6.687 → 6.701 | 2.962 → 2.991 |
| 8 | 25 L | 255 × 17.9 | 0.08 | 85.844 → 85.831 | 6.862 → 6.876 | 2.836 → 2.860 |
| 8 | 40 L | 255 × 39.9 | 0 | 90.457 → 90.458 | 9.974 → 10.033 | 3.233 → 3.266 |
| 8 | 40 L | 255 × 39.9 | 0.02 | 90.226 → 90.220 | 10.066 → 10.120 | 3.146 → 3.176 |
| 8 | 40 L | 255 × 39.9 | 0.08 | 89.538 → 89.517 | 10.067 → 10.104 | 2.878 → 2.899 |
| 8 | 60 L | 255 × 69.3 | 0 | 94.313 → 94.302 | 16.011 → 16.107 | 3.500 → 3.525 |
| 8 | 60 L | 255 × 69.3 | 0.02 | 93.856 → 93.837 | 15.682 → 15.756 | 3.319 → 3.339 |
| 8 | 60 L | 255 × 69.3 | 0.08 | 92.616 → 92.579 | 14.507 → 14.532 | 2.849 → 2.860 |

The slot changed output by −0.037 to +0.001 dB, increased delay by 0.013–0.108 ms and increased mean velocity by 0.011–0.033 m/s. The digits show numerical differences. The comparison includes both the aperture shape and the low-frequency approximation in the circular baseline. It omits nonuniform flow, finite cabinet diffraction, edge turbulence, mutual radiation and nonlinear compression. Local peak velocity and audible flow noise remain unknown.

The normalized impedance differences at orders 8 to 16 and 16 to 32 were below 0.001 and 1e-6 respectively. The order-32 result agreed with independent order-64 polar integration within 4.30e-12. These new quadrature gates keep terminal error below the existing line comparison budget. Across 401 frequencies the largest 128 to 256 section change was 4.48e-5 and the final cascade differed from RK4 by at most 1.42e-5. Fine delay estimates agreed within 0.000028 ms. The M2 holdout and hardware acceptance remain pending.

## Nonuniform outlet velocity and edge loss

Run `python verification/m3_edge.py` offline. Each of the five folded lines uses its previous geometry, net air, 10 V RMS per driver, 4 mm peak stroke and β = 0.08 bend resistance. The [synthetic scenarios](../designs/reference-monitor-01/m3-edge.json) cross three height profiles with three independent edge resistances. The comparison baseline is the previous uniform slot with no added edge resistance.

For fractional height y from 0 to 1 the in-phase velocity multiplier is 1 + a[6y(1−y)−1]. The width profile is uniform. The height average is one, so integrated flow is conserved. The uniform, center-peaked and edge-peaked cases use a = 0, 1 and −0.5. Both nonuniform profiles have the same maximum multiplier of 1.5 to isolate the effect of peak location. The edge case assumes a finite maximum at the opening lip and omits the viscous boundary layer. These are prescribed shapes with unknown physical uncertainty.

The Rayleigh integral weights source and receiver by the same profile for a power-consistent terminal load. The height overlap becomes the autocorrelation of the prescribed shape. Three-point Gaussian integration is exact for the resulting quartic. A separate linear series resistance ερc/S represents the edge pressure drop for outlet area S. The dimensionless ε values 0, 0.02 and 0.08 are sensitivity assumptions. The model excludes level-dependent separation and vortex shedding.

Peak velocity is the largest local sinusoidal amplitude over height and time, calculated as √2 times the area-mean RMS magnitude times the maximum profile multiplier at the allowed voltage. Group delay includes 1 m propagation. The following cells give 33 Hz SPL in dB, delay in ms and local peak in m/s. The last column gives the highest local peak across 20–120 Hz for the strongest added resistance.

| Pair | Air | Profile | ε = 0 | ε = 0.02 | ε = 0.08 | Band peak at ε = 0.08 |
|---|---:|---|---:|---:|---:|---:|
| 6.5 | 25 L | uniform | 86.309 / 8.948 / 4.608 | 86.108 / 8.896 / 4.470 | 85.583 / 8.650 / 4.085 | 5.22 at 24 Hz |
| 6.5 | 25 L | center | 86.314 / 8.936 / 6.898 | 86.114 / 8.886 / 6.692 | 85.590 / 8.644 / 6.117 | 7.82 at 24 Hz |
| 6.5 | 25 L | edge | 86.307 / 8.950 / 6.916 | 86.107 / 8.898 / 6.708 | 85.581 / 8.652 / 6.129 | 7.83 at 24 Hz |
| 6.5 | 40 L | uniform | 90.114 / 13.903 / 4.630 | 89.729 / 13.490 / 4.395 | 88.757 / 12.326 / 3.807 | 4.08 at 28.75 Hz |
| 6.5 | 40 L | center | 90.133 / 13.870 / 6.926 | 89.750 / 13.465 / 6.576 | 88.780 / 12.317 / 5.699 | 6.12 at 28.75 Hz |
| 6.5 | 40 L | edge | 90.110 / 13.911 / 6.950 | 89.725 / 13.496 / 6.597 | 88.751 / 12.329 / 5.713 | 6.13 at 28.75 Hz |
| 8 | 25 L | uniform | 85.831 / 6.876 / 4.045 | 85.733 / 6.874 / 3.973 | 85.471 / 6.825 / 3.756 | 7.27 at 120 Hz |
| 8 | 25 L | center | 85.832 / 6.874 / 6.061 | 85.735 / 6.872 / 5.952 | 85.474 / 6.824 / 5.628 | 10.90 at 120 Hz |
| 8 | 25 L | edge | 85.830 / 6.876 / 6.069 | 85.732 / 6.875 / 5.961 | 85.471 / 6.826 / 5.635 | 10.90 at 120 Hz |
| 8 | 40 L | uniform | 89.517 / 10.104 / 4.100 | 89.283 / 9.984 / 3.963 | 88.673 / 9.565 / 3.588 | 4.49 at 22.5 Hz |
| 8 | 40 L | center | 89.524 / 10.091 / 6.135 | 89.292 / 9.973 / 5.930 | 88.683 / 9.560 / 5.372 | 6.74 at 22.5 Hz |
| 8 | 40 L | edge | 89.515 / 10.107 / 6.154 | 89.281 / 9.986 / 5.947 | 88.670 / 9.567 / 5.385 | 6.74 at 22.5 Hz |
| 8 | 60 L | uniform | 92.579 / 14.532 / 4.044 | 92.176 / 14.042 / 3.831 | 91.164 / 12.730 / 3.305 | 3.50 at 26.75 Hz |
| 8 | 60 L | center | 92.607 / 14.513 / 6.050 | 92.206 / 14.030 / 5.733 | 91.196 / 12.733 / 4.948 | 5.25 at 26.75 Hz |
| 8 | 60 L | edge | 92.572 / 14.537 / 6.070 | 92.169 / 14.045 / 5.751 | 91.156 / 12.729 / 4.959 | 5.25 at 26.75 Hz |

All 45 cases reached the 10 V ceiling at 33 Hz. Without added edge resistance the two nonuniform shapes changed output by less than 0.03 dB and delay by less than 0.034 ms relative to uniform flow. The local peak grew by 2.01–2.32 m/s, largely set by the prescribed 1.5 multiplier. Holding profile fixed, raising ε from 0 to 0.08 reduced output by 0.36–1.42 dB, shortened delay by 0.05–1.81 ms and lowered peak velocity by 0.29–1.24 m/s. The largest sampled peak was 14.34 m/s at the 120 Hz upper endpoint for the 25 L dual 8 inch line without added edge resistance. These cases do not establish an audible noise threshold.

The five uniform baselines reproduced the prior slot results at 33 Hz. The largest normalized radiation difference from the independent polar integration was 4.38e-12. The largest normalized complex change from 128 to 256 duct sections was 3.50e-5 and the independent RK4 discrepancy was at most 1.11e-5. Fine phase steps differed by less than 0.000013 ms in group delay. The raw traces retain complex outlet flow, impedance and pressure, limited mean RMS velocity and local peak magnitude at all 401 bins. M2 holdout and hardware acceptance remain pending.

## Velocity-dependent edge loss

Run `python verification/m3_nonlinear.py` offline. The manifest and raw traces under `runs/m3-nonlinear` contain 75 single-tone sweeps. Each of the five folded geometries retains its net air, 1.6 m path, β = 0.08 bend resistance, three prescribed height profiles, 10 V RMS per driver and 4 mm peak stroke limit.

The [synthetic calibration](../designs/reference-monitor-01/m3-nonlinear.json) matches the preceding linear edge pressure drop at 5 m/s peak area-mean velocity. For instantaneous area-mean velocity v the assumed pressure drop is (3π/8) ερc v|v| / (5 m/s). The fundamental component gives effective resistance ερc/S times peak area-mean speed divided by 5 m/s. This lumped model uses the mean speed for dissipation and the prescribed profile for radiation and local peak reporting. Real loss coefficients, harmonic feedback, vortex shedding and noise remain unknown.

For fixed unit outlet flow the linear network variables are affine in terminal resistance. Bisection solves for the flow amplitude where voltage or excursion first reaches its ceiling. The solve updates resistance at each trial drive. All 33 Hz cases were voltage-limited. Group delay is the phase slope of the fundamental at fixed 10 V, including the 1 m flight time. The trace arrays contain the 401 grid points followed by the four phase probes at 33 ± 0.025 and 33 ± 0.0025 Hz. Complex quantities use the original RMS terminal reference.

Each cell shows linear → quadratic predictions at 33 Hz. Peak is the local sinusoidal peak in m/s. The last column gives the maximum local peak for the quadratic model on the sampled 20–120 Hz grid.

| Pair | Air | Profile | ε | SPL dB | Delay ms | Peak m/s | Band peak m/s at Hz |
|---|---:|---|---:|---:|---:|---:|---|
| 6.5 | 25 | center | 0.02 | 86.114 → 86.134 | 8.886 → 8.856 | 6.692 → 6.713 | 9.005 at 24.5 |
| 6.5 | 25 | center | 0.08 | 85.590 → 85.698 | 8.644 → 8.578 | 6.117 → 6.240 | 7.764 at 24 |
| 6.5 | 25 | edge | 0.02 | 86.107 → 86.127 | 8.898 → 8.868 | 6.708 → 6.729 | 8.972 at 24.75 |
| 6.5 | 25 | edge | 0.08 | 85.581 → 85.688 | 8.652 → 8.585 | 6.129 → 6.252 | 7.771 at 24 |
| 6.5 | 25 | uniform | 0.02 | 86.108 → 86.128 | 8.896 → 8.866 | 4.470 → 4.484 | 5.984 at 24.5 |
| 6.5 | 25 | uniform | 0.08 | 85.583 → 85.690 | 8.650 → 8.584 | 4.085 → 4.166 | 5.180 at 24 |
| 6.5 | 40 | center | 0.02 | 89.750 → 89.793 | 13.465 → 13.446 | 6.576 → 6.615 | 7.209 at 29.5 |
| 6.5 | 40 | center | 0.08 | 88.780 → 89.027 | 12.317 → 12.437 | 5.699 → 5.922 | 6.316 at 29 |
| 6.5 | 40 | edge | 0.02 | 89.725 → 89.767 | 13.496 → 13.476 | 6.597 → 6.636 | 7.221 at 29.5 |
| 6.5 | 40 | edge | 0.08 | 88.751 → 88.996 | 12.329 → 12.448 | 5.713 → 5.936 | 6.322 at 29 |
| 6.5 | 40 | uniform | 0.02 | 89.729 → 89.772 | 13.490 → 13.470 | 4.395 → 4.421 | 4.812 at 29.5 |
| 6.5 | 40 | uniform | 0.08 | 88.757 → 89.002 | 12.326 → 12.446 | 3.807 → 3.955 | 4.214 at 29 |
| 8 | 25 | center | 0.02 | 85.735 → 85.754 | 6.872 → 6.859 | 5.952 → 5.974 | 12.655 at 120 |
| 8 | 25 | center | 0.08 | 85.474 → 85.551 | 6.824 → 6.787 | 5.628 → 5.730 | 10.072 at 120 |
| 8 | 25 | edge | 0.02 | 85.732 → 85.752 | 6.875 → 6.861 | 5.961 → 5.983 | 12.659 at 120 |
| 8 | 25 | edge | 0.08 | 85.471 → 85.547 | 6.826 → 6.788 | 5.635 → 5.737 | 10.074 at 120 |
| 8 | 25 | uniform | 0.02 | 85.733 → 85.752 | 6.874 → 6.860 | 3.973 → 3.987 | 8.439 at 120 |
| 8 | 25 | uniform | 0.08 | 85.471 → 85.548 | 6.825 → 6.788 | 3.756 → 3.823 | 6.716 at 120 |
| 8 | 40 | center | 0.02 | 89.292 → 89.338 | 9.973 → 9.966 | 5.930 → 5.971 | 7.887 at 23.5 |
| 8 | 40 | center | 0.08 | 88.683 → 88.879 | 9.560 → 9.594 | 5.372 → 5.556 | 6.848 at 22.75 |
| 8 | 40 | edge | 0.02 | 89.281 → 89.327 | 9.986 → 9.978 | 5.947 → 5.988 | 7.896 at 23.5 |
| 8 | 40 | edge | 0.08 | 88.670 → 88.865 | 9.567 → 9.600 | 5.385 → 5.568 | 6.851 at 22.75 |
| 8 | 40 | uniform | 0.02 | 89.283 → 89.329 | 9.984 → 9.976 | 3.963 → 3.990 | 5.263 at 23.5 |
| 8 | 40 | uniform | 0.08 | 88.673 → 88.868 | 9.565 → 9.599 | 3.588 → 3.711 | 4.567 at 22.75 |
| 8 | 60 | center | 0.02 | 92.206 → 92.294 | 14.030 → 14.085 | 5.733 → 5.802 | 6.294 at 27.75 |
| 8 | 60 | center | 0.08 | 91.196 → 91.569 | 12.733 → 13.078 | 4.948 → 5.237 | 5.557 at 27 |
| 8 | 60 | edge | 0.02 | 92.169 → 92.256 | 14.045 → 14.099 | 5.751 → 5.819 | 6.294 at 27.75 |
| 8 | 60 | edge | 0.08 | 91.156 → 91.528 | 12.729 → 13.076 | 4.959 → 5.249 | 5.555 at 27 |
| 8 | 60 | uniform | 0.02 | 92.176 → 92.264 | 14.042 → 14.097 | 3.831 → 3.877 | 4.196 at 27.75 |
| 8 | 60 | uniform | 0.08 | 91.164 → 91.536 | 12.730 → 13.076 | 3.305 → 3.498 | 3.704 at 27 |

The 33 Hz area-mean peak stayed below the assumed matching speed, so the quadratic model reduced effective loss. At ε = 0.02 the SPL change was +0.019 to +0.088 dB. At ε = 0.08 it was +0.077 to +0.374 dB, delay changed by −0.067 to +0.347 ms and peak speed increased by 0.068 to 0.290 m/s. At 120 Hz the 25 L dual 8 inch edge-peaked case instead dropped from 10.904 to 10.074 m/s at ε = 0.08. That frequency is the sweep boundary.

The 128, 256 and 512 section studies used the existing 0.001 normalized complex gate. The largest final change was 7.62e-6. The 1024-step independent RK4 and coupled matrix check at the solved impedance and drive differed by at most 2.61e-6. Tightening the dimensionless constraint residual from 1e-9 to 1e-10 changed results by at most 7.53e-10, below the new 1e-7 gate chosen to keep root error below section error. Fine phase estimates agreed within 0.000013 ms. Tests cover a sampled quadratic waveform, a closed-form resistive source, stroke limiting, invalid inputs and iteration exhaustion. The M2 holdout and hardware acceptance remain pending.

## Independent passive-radiator tuning check

Run `python verification/m3_tuning.py` offline. The manifest and complex responses under `runs/m3-tuning` cover both synthetic pairs with the original 10 V RMS per driver and 4 mm peak limits. The radiator has 0.31 kg mass M, 0.001 m/N suspension compliance C, 0.025 m² area S and 2 N s/m damping R. These are exact synthetic assumptions with unknown physical uncertainty.

With the active cones stationary, a displacement x compresses the box by Sx. The restoring stiffness is K = 1/C + ρc²S²/V. The lossless mechanical reference is √(K/M)/(2π). Independently, bisection locates the zero of the acoustic network's injected flow per unit radiator flow with damping set to zero. With damping restored, the radiator-to-injected flow gain peaks at √(K/M − R²/(2M²))/(2π). A five-point derivative of the squared inverse gain locates this peak numerically. Both checks use the passive subsystem alone from 5 to 30 Hz.

| Net air | Lossless tuning, Hz | Damped flow gain peak, Hz | Cone minimum bin, Hz, both sizes | SPL maximum bin, Hz, 6.5 / 8 inch |
|---|---:|---:|---:|---:|
| 25 L | 19.2381 | 19.2244 | 20 | 107.50 / 111.25 |
| 40 L | 16.1851 | 16.1688 | 120 | 112.50 / 118.50 |
| 60 L | 14.2083 | 14.1897 | 120 | 120 / 120 |

Both pair sizes share the same passive subsystem. Every tuning frequency lies below the synthetic drivers' 20–120 Hz validity range. The last two columns show sampled extrema at 10 V on the coupled 0.25 Hz grid before stroke limiting. Endpoints indicate a band boundary. The raw rows include stroke-limited predictions. Verifying coupled behavior at tuning requires driver inputs valid below 20 Hz.

Tightening the root tolerance from 1e-6 to 1e-7 Hz gave maximum errors of 4.16e-8 Hz for lossless tuning and 3.46e-8 Hz for the damped gain peak. The coupled response uses the existing independent matrix check. These results address the M3 passive tuning reference. Independent M2 holdout data and hardware correlation remain pending.

## Coupled passive radiator from 10 to 120 Hz

Run `python verification/m3_low_frequency.py` offline. Revision 2 synthetic drivers use the same M3 motor, mass, compliance, damping and area as the original pairs. The extension assumes constant lumped parameters through 10 Hz. This assumption applies only to the synthetic fixtures. The 0.25 Hz grid contains 441 frequencies per case. The run also evaluates the damped system directly at each tuning frequency and at refined excursion extrema. Complex pressures use the common 1 m full-space reference.

### At the lossless tuning frequency

The passive subsystem sets tuning. Damped radiator flow gain peaks at 19.224, 16.169 and 14.190 Hz for 25, 40 and 60 L. The coupled cone minimum is a separate feature. Motion columns below show one-way peak demand per cone and for the single radiator at 10 V RMS per driver. The permitted drive scales both motions to keep each at or below 4 mm. The 10 V output is an over-limit linear prediction in all six rows.

| Pair | Air | Tuning Hz | Cone minimum Hz | Cone mm | Radiator mm | Allowed V RMS | SPL at 10 V | Limited SPL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 6.5 inch | 25 L | 19.238 | 19.280 | 0.428 | 7.507 | 5.329 | 79.35 | 73.88 |
| 6.5 inch | 40 L | 16.185 | 16.259 | 0.891 | 11.593 | 3.450 | 80.14 | 70.90 |
| 6.5 inch | 60 L | 14.208 | 14.327 | 1.647 | 16.283 | 2.457 | 80.85 | 68.66 |
| 8 inch | 25 L | 19.238 | 19.273 | 0.272 | 6.993 | 5.720 | 78.73 | 73.88 |
| 8 inch | 40 L | 16.185 | 16.244 | 0.570 | 10.887 | 3.674 | 79.59 | 70.90 |
| 8 inch | 60 L | 14.208 | 14.302 | 1.073 | 15.549 | 2.573 | 80.45 | 68.66 |

All SPL values are dB re 20 µPa. The radiator reaches its stroke limit first at tuning. At a given volume the radiator and cavity fix the complex ratio between injected and radiated flow. Equal radiator stroke therefore produces equal limited output at tuning for both pairs, with different voltage requirements.

### Below tuning and across the band

The largest radiator demand occurs below tuning in every case. The following peak frequencies come from the coupled 10 V solution. The voltage column applies at that peak. Output at 10 and 33 Hz uses the voltage and stroke ceilings at each respective frequency.

| Pair | Air | Radiator peak Hz | Peak demand mm | Allowed V RMS | Limited 10 Hz dB | Limited 33 Hz dB |
|---|---:|---:|---:|---:|---:|---:|
| 6.5 inch | 25 L | 14.280 | 27.305 | 1.465 | 39.73 | 85.81 |
| 6.5 inch | 40 L | 13.433 | 30.964 | 1.292 | 43.81 | 86.53 |
| 6.5 inch | 60 L | 12.632 | 33.168 | 1.206 | 47.33 | 85.92 |
| 8 inch | 25 L | 13.223 | 29.149 | 1.372 | 39.73 | 86.21 |
| 8 inch | 40 L | 12.708 | 32.463 | 1.232 | 43.81 | 88.36 |
| 8 inch | 60 L | 12.157 | 35.114 | 1.139 | 47.33 | 89.25 |

The run preserves raw traces in `runs/m3-low-frequency`. All 401 overlapping bins per pair and volume reproduced the earlier pressure, stroke and limited output. An independent displacement calculation balances the two moving systems against the common cavity stiffness and motor back EMF. Its largest normalized complex discrepancy was 1.69e-15. Reducing the centered derivative step from 0.01 to 0.001 Hz shifted the 10–30 Hz excursion extrema by at most 0.000046 Hz, below a 0.001 Hz gate chosen for the reported precision. The passive tuning reference and coupled matrix checks also passed.

These isolated-tone limits omit nonlinear suspension behavior, thermal compression and amplifier current limits. M2 independent holdout and physical acceptance remain pending.

## Larger and dual passive radiators at 33 Hz

Run `python verification/m3_radiators.py` offline. The 24 sweeps use the same 10–120 Hz woofer pairs, 10 V RMS ceiling per driver, 4 mm one-way peak stroke per moving element and 25, 40 or 60 L net air. The [synthetic area and count study](../designs/reference-monitor-01/m3-radiators.json) keeps each passive piston's mass at 310 g, suspension compliance at 0.001 m/N and damping at 2 N s/m. No mass retuning was applied. The larger unit is a hypothetical area change. Its frame, depth and displacement are unknown. Maintaining net air requires separate gross volume and mounting checks, especially for dual units.

For N identical passive pistons of area S in the same cavity, the common-motion equivalent has area NS, mass NM, resistance NR and compliance C/N. Each radiator moves by the total passive flow divided by NS and angular frequency in magnitude. The lossless blocked-cone tuning follows from the per-piston stiffness 1/C + Nρc²S²/V. An independent force-balance matrix solves a separate displacement for each woofer and each radiator. The compact-source approximation assumes coherent output without spacing or orientation effects.

### Tuning and excursion

Tuning is in Hz. All motion values are mm peak per piston. The two motion pairs give woofer / radiator at 33 Hz, first at 10 V and then at the allowed voltage. SPL is limited dB at 33 Hz, 1 m full space. The final column shows the largest sampled radiator demand at 10 V across 10–120 Hz, including over-limit predictions.

| Pair | Air | PR count × cm² each | Tuning | 10 V motion | Allowed V | Limited motion | Limit | SPL | Band demand mm at Hz |
|---|---:|---|---:|---:|---:|---:|---|---:|---|
| 6.5 | 25 L | 1 × 250 | 19.24 | 3.20 / 1.54 | 10.00 | 3.20 / 1.54 | voltage | 85.81 | 27.30 at 14.25 |
| 6.5 | 25 L | 1 × 400 | 28.64 | 1.51 / 3.07 | 10.00 | 1.51 / 3.07 | voltage | 87.74 | 15.06 at 19.75 |
| 6.5 | 25 L | 2 × 250 | 25.66 | 2.21 / 1.77 | 10.00 | 2.21 / 1.77 | voltage | 87.05 | 12.75 at 18 |
| 6.5 | 25 L | 2 × 400 | 39.48 | 3.32 / 3.91 | 10.00 | 3.32 / 3.91 | voltage | 89.82 | 6.02 at 25.5 |
| 6.5 | 40 L | 1 × 250 | 16.19 | 4.46 / 1.16 | 8.98 | 4.00 / 1.05 | cone | 86.53 | 30.92 at 13.5 |
| 6.5 | 40 L | 1 × 400 | 23.31 | 3.59 / 2.27 | 10.00 | 3.59 / 2.27 | voltage | 89.19 | 19.03 at 18.25 |
| 6.5 | 40 L | 2 × 250 | 21.03 | 3.95 / 1.32 | 10.00 | 3.95 / 1.32 | voltage | 88.55 | 15.73 at 16.75 |
| 6.5 | 40 L | 2 × 400 | 31.70 | 0.85 / 3.23 | 10.00 | 0.85 / 3.23 | voltage | 92.24 | 7.95 at 24.25 |
| 6.5 | 60 L | 1 × 250 | 14.21 | 5.31 / 0.86 | 7.54 | 4.00 / 0.65 | cone | 85.92 | 32.91 at 12.75 |
| 6.5 | 60 L | 1 × 400 | 19.73 | 4.90 / 1.61 | 8.17 | 4.00 / 1.32 | cone | 87.98 | 23.34 at 16.75 |
| 6.5 | 60 L | 2 × 250 | 17.95 | 5.06 / 0.95 | 7.90 | 4.00 / 0.75 | cone | 87.18 | 18.67 at 15.5 |
| 6.5 | 60 L | 2 × 400 | 26.40 | 3.72 / 2.18 | 10.00 | 3.72 / 2.18 | voltage | 92.36 | 10.51 at 22 |
| 8 | 25 L | 1 × 250 | 19.24 | 2.28 / 1.61 | 10.00 | 2.28 / 1.61 | voltage | 86.21 | 29.15 at 13.25 |
| 8 | 25 L | 1 × 400 | 28.64 | 1.00 / 3.00 | 10.00 | 1.00 / 3.00 | voltage | 87.53 | 16.29 at 17.5 |
| 8 | 25 L | 2 × 250 | 25.66 | 1.52 / 1.78 | 10.00 | 1.52 / 1.78 | voltage | 87.08 | 13.72 at 16.25 |
| 8 | 25 L | 2 × 400 | 39.48 | 1.98 / 3.42 | 10.00 | 1.98 / 3.42 | voltage | 88.67 | 6.64 at 22 |
| 8 | 40 L | 1 × 250 | 16.19 | 3.37 / 1.29 | 10.00 | 3.37 / 1.29 | voltage | 88.36 | 32.45 at 12.75 |
| 8 | 40 L | 1 × 400 | 23.31 | 2.61 / 2.42 | 10.00 | 2.61 / 2.42 | voltage | 89.74 | 19.57 at 16.75 |
| 8 | 40 L | 2 × 250 | 21.03 | 2.92 / 1.43 | 10.00 | 2.92 / 1.43 | voltage | 89.24 | 16.24 at 15.5 |
| 8 | 40 L | 2 × 400 | 31.70 | 0.55 / 3.08 | 10.00 | 0.55 / 3.08 | voltage | 91.84 | 8.16 at 21.75 |
| 8 | 60 L | 1 × 250 | 14.21 | 4.16 / 0.99 | 9.62 | 4.00 / 0.95 | cone | 89.25 | 34.99 at 12.25 |
| 8 | 60 L | 1 × 400 | 19.73 | 3.77 / 1.82 | 10.00 | 3.77 / 1.82 | voltage | 90.79 | 23.49 at 15.75 |
| 8 | 60 L | 2 × 250 | 17.95 | 3.93 / 1.08 | 10.00 | 3.93 / 1.08 | voltage | 90.35 | 19.02 at 14.75 |
| 8 | 60 L | 2 × 400 | 26.40 | 2.72 / 2.34 | 10.00 | 2.72 / 2.34 | voltage | 92.97 | 10.33 at 20.5 |

At 33 Hz the woofer stroke limits five cases and voltage limits nineteen. The largest radiator demand at this frequency is 3.91 mm per unit for the 25 L dual 6.5 inch pair with two 400 cm² radiators. Across the band every case exceeds the 4 mm radiator stroke at some frequency under the unprotected 10 V drive. For two 400 cm² units the largest sampled demand ranges from 6.02 to 10.51 mm per unit. The first active constraint at that frequency can be the woofer.

The passive-only bracket extends to 50 Hz to include the 39.48 Hz tuning. The existing tenfold root refinement gave a maximum tuning error of 4.09e-8 Hz. The independent individual-piston reference agreed within 2.35e-15 normalized complex error across all 441 bins per sweep. All six original single 250 cm² traces matched the prior study exactly. The manifest and raw complex data are under `runs/m3-radiators`. Nonlinear travel, mechanical matching, thermal limits, physical fit and M2 independent holdout remain unverified.

## Dual 400 cm² radiators retuned to 33 Hz

Run `python verification/m3_retune.py` offline. The target list in `designs/reference-monitor-01/m3-retune.json` drives six sweeps per target plus six shared 310 g controls. For two identical pistons of area S each, the total moving mass per radiator is (1/C + 2ρc²S²/V)/(2πf)² for lossless tuning with the woofer cones blocked. This gives 443.59, 285.97 and 198.40 g each at 25, 40 and 60 L net. Only 25 L permits tuning by adding mass to a fixed 310 g unit. Availability of lighter assemblies and cabinet fit are unknown. Suspension compliance and loss remain 0.001 m/N and 2 N·s/m per radiator. All parameters are synthetic and exact for calculation. Physical uncertainty is unknown.

At 33 Hz each arrow runs from baseline to retuned. Motion is peak mm per piston at the permitted drive, SPL is dB re 20 µPa at 1 m full space. Each woofer has a 10 V RMS ceiling and all pistons have 4 mm peak travel. All controls reach the voltage ceiling. The last column shows retuned radiator demand at 10 V across 10–120 Hz, sampled every 0.25 Hz.

| Woofer pair | Net L | Tuning Hz | Woofer mm | Radiator mm | Retuned V | Limited SPL | Δ dB | Band max mm at Hz |
|---|---:|---|---|---|---:|---|---:|---|
| 6.5 in | 25 | 39.48 → 33 | 3.32 → 0.15 | 3.91 → 2.39 | 10 | 89.82 → 88.87 | −0.96 | 7.24 at 21.75 |
| 6.5 in | 40 | 31.70 → 33 | 0.85 → 0.36 | 3.23 → 3.72 | 10 | 92.24 → 92.70 | +0.46 | 7.61 at 25 |
| 6.5 in | 60 | 26.40 → 33 | 3.72 → 0.59 | 2.18 → 4.00 | 7.60 | 92.36 → 93.35 | +0.99 | 8.31 at 27.75 |
| 8 in | 25 | 39.48 → 33 | 1.98 → 0.09 | 3.42 → 2.22 | 10 | 88.67 → 88.22 | −0.45 | 7.91 at 19 |
| 8 in | 40 | 31.70 → 33 | 0.55 → 0.23 | 3.08 → 3.47 | 10 | 91.84 → 92.10 | +0.26 | 7.82 at 22.5 |
| 8 in | 60 | 26.40 → 33 | 2.72 → 0.40 | 2.34 → 4.00 | 8.07 | 92.97 → 93.35 | +0.38 | 8.17 at 25.75 |

At 60 L the radiators demand 5.26 and 4.96 mm respectively at 10 V and 33 Hz, requiring the stated voltage reductions. All six retuned systems exceed both travel limits somewhere in the band at full drive. Pointwise limiting gives a sine envelope. Broadband protection remains unresolved.

All six control traces reproduced the previous dual 400 cm² rows exactly. Refining bisection from 1e-6 to 1e-7 Hz gave maximum final tuning error below 3.73e-8 Hz across all twelve sweeps. The independent four-piston force balance agreed within 1.40e-15 normalized complex error across 441 bins per sweep. See `runs/m3-retune` for local manifests and raw complex results. Tuning alone establishes neither the A01 band edge nor A07 headroom. Hardware acceptance and the independent M2 holdout remain pending.

## Fixed-drive high-pass and travel sweep

Run `python verification/m3_protection.py` offline. The study crosses the six pairs and net volumes above with 11 blocked-cone tunings (28–38 Hz in 1 Hz steps), four analog fourth-order Butterworth high-pass corners and three assumed radiator travel ratings. The corners span the observed region of excessive travel below tuning. Ratings of 4, 6 and 8 mm per radiator test the previous limit and two hypothetical increases without changing suspension or damping. Woofer limits remain 10 V RMS and 4 mm peak per driver. The input is a 10 V RMS equivalent sine before filtering. Both channels share the same filter. No gain compensation or per-frequency attenuation beyond that filter is allowed.

Reject any case exceeding travel anywhere on the refined 10–120 Hz grid. Filter magnitude never exceeds unity. Output is the protected 33 Hz SPL at 1 m full space for passing cases only. Ranges below include all three ratings. A dash means no passing case.

| Woofer pair | Net L | Pass / 132 | Woofer only failed | Radiator only failed | Both failed | 33 Hz dB |
|---|---:|---:|---:|---:|---:|---|
| 6.5 in | 25 | 48 | 59 | 0 | 25 | 85.19–87.60 |
| 6.5 in | 40 | 0 | 83 | 0 | 49 | — |
| 6.5 in | 60 | 0 | 57 | 0 | 75 | — |
| 8 in | 25 | 78 | 38 | 0 | 16 | 85.02–87.63 |
| 8 in | 40 | 58 | 35 | 5 | 34 | 88.46–91.41 |
| 8 in | 60 | 39 | 29 | 12 | 52 | 91.04–94.19 |

Passing tuning intervals in Hz are inclusive. Each row lists the complete set at that corner. Omitted combinations all failed, including every 20 Hz filter.

| Pair | Net L | Corner Hz | 4 mm | 6 mm | 8 mm |
|---|---:|---:|---|---|---|
| 6.5 in | 25 | 28 | 28–32 | 28–32 | 28–32 |
| 6.5 in | 25 | 32 | 28–38 | 28–38 | 28–38 |
| 8 in | 25 | 24 | 28–31 | 28–31 | 28–31 |
| 8 in | 25 | 28 | 28–38 | 28–38 | 28–38 |
| 8 in | 25 | 32 | 28–38 | 28–38 | 28–38 |
| 8 in | 40 | 24 | — | 28 | 28 |
| 8 in | 40 | 28 | 28–32 | 28–36 | 28–36 |
| 8 in | 40 | 32 | 28–38 | 28–38 | 28–38 |
| 8 in | 60 | 28 | — | 28–33 | 28–33 |
| 8 in | 60 | 32 | 28–32 | 28–38 | 28–38 |

223 of 792 pass, representing 80 distinct pair, volume, tuning and filter combinations. Of these, 63 pass at 4 mm and all 80 pass at 6 and 8 mm. The lowest peak woofer demands for dual 6.5 inch units in 40 and 60 L are 4.082 mm at 60.625 Hz and 4.455 mm at 55.3125 Hz respectively. Of the 223 passing cases, 71 require moving masses below 310 g per radiator.

The 66 acoustic solutions share complex filter factors across travel ratings. Raw data retain the 0.25 Hz complex traces and filter responses relative to simultaneous filter inputs at time zero. Each refined response was checked against independent four-piston force balance at 7041 frequencies (maximum normalized complex error below 2.50e-15). Tenfold bisection refinement gave final tuning error below 3.82e-8 Hz. Filter gain was checked against the Butterworth magnitude law and complex phase against a pole-product fixture. Halving grid spacing from 1/32 to 1/64 Hz changed peak motion by at most 0.000070 mm with zero classification changes. The 0.001 mm numerical convergence gate resolves travel to a micrometre. The nearest sampled decision margin was 0.00203 mm.

See `runs/m3-protection/<run-id>` for the manifest, raw results and derived all.csv and feasible.csv. Feasibility covers only the stated linear sine constraints. Physical tolerance, fit, achievable mass and stroke, transient protection, thermal limits and distortion remain unknown. This study does not establish A01, A07 or independent M2 acceptance.

## Packaging, tolerances and protected response of the 80 survivors

Run `python verification/m3_survivors.py` offline. The solver regenerates the preceding sweep and collapses duplicate travel ratings. Each alignment keeps its tuning mass, filter, net volume and 10 V RMS input. Each woofer retains its 4 mm stroke limit. The minimum radiator rating listed is the smallest of 4, 6 or 8 mm that accommodates the full trial set.

The previous 205 mm frame cannot contain a 400 cm² piston (226 mm equivalent diameter). The synthetic rear layout assumes two stacked 260 mm frames, 235 mm openings, 80 mm internal depth and 1 L displacement each, including any tuning mass. Front woofers are stacked on the opposite face. Keep 20 mm edges, gap and rear clearance, 18 mm walls, 1 L structure and no electronics allocation. Internal width and height are 300 and 580 mm. Depth follows from net air plus all displacements, reserving inward radiator travel in the clearance check. The 25 L cases lack 25.0 mm (6.5 inch) or 39.3 mm (8 inch). These conflicts apply to this layout only. At 40 and 60 L the dual 8 inch outer envelopes are 336 × 616 × 296.9 and 336 × 616 × 411.9 mm respectively. This envelope check assumes compact coherent sources and does not simulate cabinet diffraction, detailed hardware, bracing placement or desk fit.

Use nominal values, all 16 joint ±5% corners of woofer and radiator moving mass and compliance, then separate ±5% changes of Re, Bl, woofer mechanical damping and radiator mechanical damping. Both units of each pair vary together. These 25 trials per alignment sample sensitivity with unknown physical distributions. They do not bound arbitrary mismatches or establish production yield.

Of 80 alignments, 39 failed clearance alone, 3 failed clearance and woofer travel, and 4 failed woofer travel alone. The 34 conditional passes below use dual 8 inch woofers and two 400 cm² radiators. Tuning intervals include each integer Hz.

| Net L | High-pass Hz | Tuning at minimum 4 mm | Tuning requiring 6 mm | Count |
|---|---:|---|---|---:|
| 40 | 28 | 28–31 | 32–34 | 7 |
| 40 | 32 | 28–38 | — | 11 |
| 60 | 28 | — | 28–32 | 5 |
| 60 | 32 | 28–31 | 32–38 | 11 |

The following ranges cover all 25 trials for each passing alignment. Level is full-space at 1 m. Delay includes filter, acoustic response and propagation from the common input reference. Flatness is unsmoothed peak-to-peak level variation over 33–100 Hz, including low-end rolloff.

| Net L | Nominal 33 Hz dB | All trials 33 Hz dB | 33 Hz delay ms | 33–100 Hz variation dB |
|---|---|---|---|---|
| 40 | 88.46–91.23 | 88.07–91.66 | 25.52–38.14 | 9.61–13.08 |
| 60 | 91.04–93.93 | 90.58–94.34 | 27.38–44.02 | 6.36–10.18 |

All 34 still show substantial response variation. No LF flatness or acoustic group-delay pass threshold is defined. A01 and A02 require the 500 Hz–2 kHz reference outside this model, and A08 concerns digital latency. Only fit and protected travel determine conditional status. Equalization could consume travel margin and would need another check. Hardware acceptance and independent M2 holdout remain pending.

Each nominal result reproduced the parent stroke and 33 Hz level within 1e-9 in mm and dB. Across 2,000 trials, independent mechanical agreement was within 2.0e-15 normalized complex error. Refining 1/32 to 1/64 Hz spacing left classifications unchanged. Maximum changes were 0.000033 mm, 0.00000038 dB and 0.000073 ms. Numerical gates of 0.001 mm, dB and ms resolve changes below the displayed precision. A pure delay fixture checks the phase derivative. The history max_errors order is complex error, mm, dB, ms. Local `runs/m3-survivors` stores manifests, CSV summaries and raw data. Decode each base64 trace as little-endian complex128 in field order (pressure, woofer velocity, total radiator flow), each with 441 bins from 10 to 120 Hz. CSV min and upper columns span all trials.

## Constrained equalization of the 34 conditional survivors

Run `python verification/m3_eq.py`. The frozen list in `designs/reference-monitor-01/m3-eq.json` comes from the preceding d756e2b study. It records the source result hash and the original minimum radiator ratings. All 850 baseline trial traces and metrics reproduced the archived values exactly. Each alignment retains the same air volume, woofer pair, tuning, 10 V RMS input, fourth-order high-pass and 4 mm woofer and 4 or 6 mm radiator limits. Geometry is unchanged.

To preserve 33 Hz level without consuming extra travel, use a single analog section per configuration, shared across both channels and all 25 previous sensitivity trials. For s = j f/33 and a = 10^(-cut_dB/20), use H = [a(1+s²)+s/Q]/[1+s²+s/Q]. Its magnitude is unity at 33 Hz and bounded by unity elsewhere. Cuts of 0–18 dB span the observed rise with margin. Q of 0.5–3 bounds added center delay to about 25.3 ms. These are exploratory filter choices. Minimize the largest 33–100 Hz peak-to-peak variation over all trials on a 0.25 Hz grid. Start at 1 dB and 0.1 Q spacing, then refine locally tenfold three times. This finite search does not establish a global optimum. Sixteen solutions reach Q = 3.

All 18 configurations in 40 L and all 16 in 60 L retain conditional fit and travel status. The following ranges span all trials, including nominal. Output is full-space at 1 m. Delay includes propagation, protection and EQ. Travel is the largest 10–120 Hz peak per piston across each volume group.

| Net L | 33–100 Hz variation dB before → after | 33 Hz SPL dB unchanged | 33 Hz delay ms before → after | Woofer mm before → after | Radiator mm before → after |
|---|---|---|---|---|---|
| 40 | 9.61–13.08 → 0.79–1.79 | 88.07–91.66 | 25.52–38.14 → 43.93–60.30 | 3.85 → 2.72 | 4.51 → 3.92 |
| 60 | 6.36–10.18 → 0.57–2.89 | 90.58–94.34 | 27.38–44.02 → 41.56–63.39 | 3.90 → 3.35 | 5.56 → 5.10 |

Every trial improved by at least 5.26 dB in peak-to-peak variation. The added 33 Hz delay was 17.28–22.73 ms in 40 L and 12.54–19.42 ms in 60 L. Maximum protected terminal drive after EQ was 9.022 V RMS. The flatter response comes from reducing output away from 33 Hz. Match the upper bass and crossover again before considering this filter in a complete system. No LF ripple or group-delay pass threshold was imposed. A01, A02, digital tracking latency, physical tolerances, distortion, thermal limits and the independent M2 holdout remain unverified.

Final parameter refinement changed the search score by at most 0.00311 dB (gate 0.005 dB). The dense check changed the score by less than 0.00098 dB (gate 0.01 dB). These numerical gates keep sensitivity to search resolution near or below reporting precision. Refinement from 1/32 to 1/64 Hz changed excursion by less than 0.000028 mm, level metrics by less than 0.000017 dB and delay by less than 0.000292 ms. Independent mechanical error was below 1.52e-15. The center phase derivative agreed with 2000 Q (1−a)/(2π·33) ms within 0.000075 ms. Fixtures check the complex pole product, known inverse and failures.

Under `runs/m3-eq`, comparison.csv contains settings, nominal results and trial bounds. The manifest and raw.json preserve checks, factors and complex before/after traces using the preceding field order, timing and encoding. Trial bounds describe sensitivity within the same set used for fitting. They do not estimate production yield.
