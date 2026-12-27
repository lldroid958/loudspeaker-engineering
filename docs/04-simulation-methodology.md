# 04 · Simulation methodology

## Python workflow

1. Import driver data with manufacturer, model, sample ID, source URL or measurement ID, revision, units, uncertainty and drive level. Check Fs against moving mass and compliance. Flag conflicts for review. Separate nominal data from measured samples.
2. Use NumPy and SciPy to solve impedance, cone velocity and acoustic load. Calculate peak displacement from RMS velocity as sqrt(2)|v|/ω for a sine. Evaluate each enclosure against the same voltage, excursion and volume limits. Model lines by transfer matrices and check convergence as sections double.
3. Generate parametric surfaces with CadQuery and Gmsh. Check watertight boundaries, normals, driver tags, units and minimum spacings. Use electroacPy or Bempp-cl for radiation after verifying compatibility on a small benchmark. Begin near six elements per wavelength, refine edges and apertures, then verify convergence.
4. Compute one complex response per independent source on a common frequency and angular grid. Keep passive boundary conditions fixed. Include port output with correct phase. Replace rigid piston assumptions near breakup with measured radiation. Cross-check overlapping bands before joining local and full models.
5. Cache H[frequency, direction, source] in Pa/V. For a fixed linear system evaluate p = sum(H × applied voltage) including filters and delays. Recompute H when geometry, loading or boundary conditions change. Explore acoustic fourth-order Linkwitz–Riley targets initially. Check realized slopes and digital stability.
6. Reject hard limit violations before ranking. Retain a Pareto set over coverage error, bass headroom, size, latency and cost. Repeat with measured tolerance distributions and preserve correlations. Report yield and worst cases on a held-out sample set. Label assumed perturbations as sensitivity studies.
7. Apply the [internal enclosure workflow](09-enclosure-design.md) before final exterior ranking. Screen locally with reduced models, then solve shortlisted cavities and structures with coupled acoustic and structural FEM. Check panel motion with accelerometers. Use CFD only if port or line outlet measurements leave an unresolved issue. Fit thermal and nonlinear parameters on separate data from validation.

## M3 enclosure runs

Run the [line fixtures and fold checks](08-transmission-line-design.md) locally before sweeping. Include the geometry revision, ordered sections, junctions, damping data, termination model and channel timing in the manifest inputs and cache key. Store complex electrical impedance, cone velocities, mouth flow and separate and summed pressures on the declared grid. Reject unit conflicts, nonfinite values, incomplete grids and unconverged results before scoring. Keep large arrays outside Git with checksums in the manifest.

## Reproducibility contract

Every run writes a JSON manifest with run ID, UTC time, Git SHA and dirty patch hash, input hashes, source IDs, seed, environment lock or container digest, solver and precision, CPU/GPU, mesh and grid definitions, boundary conditions, units, convergence history, warnings, runtime, peak memory and output checksums. Preserve raw results separately from plots. Cache keys include every physics input, solver version and numerical setting. Failed runs cannot supply cached results.

## Numerical gates

For M1 fixtures require relative error ≤0.1% for nonzero analytic scalar checks and normalized cancellation residual ≤1e-6. For waves compare three mesh levels on a representative subset. Require final two levels within 0.25 dB and 3° at points within 30 dB of the frequency-specific maximum. At deeper nulls report absolute complex error normalized to that maximum and require ≤0.01. Repeat after tightening solver tolerance tenfold. Reserve an independent angular grid for acceptance. Save failing points and investigate oscillatory convergence.

References include [electroacPy](https://electroacpy.readthedocs.io/en/latest/) and [Bempp assembly options](https://bempp.com/handbook/core/assembling_operators.html).
