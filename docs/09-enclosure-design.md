# 09 · Internal enclosure design and coupled simulation

Which internal changes improve the sound outside a buildable cabinet? Apply this study to every shortlisted loading from M3D. Keep product constraints in the [design record](../designs/reference-monitor-01/README.md). These are planned simulations and prototype diagnostics. No enclosure performance has been established.

## Common inputs and controls

Generate air and solid domains from the same revision of the parametric CAD assembly. Store dimensions in m, clear areas in m² and net volumes in m³. Reconcile each cavity with the displacement ledger, counting each obstruction once. Check sealed boundaries, intended connections, joint access, tool clearances, full moving envelopes and build tolerances. Distinguish missing dimensions from proven interference.

Record source, units, uncertainty, environmental conditions and valid frequency and drive ranges for every input. Define the comparison grid, crossover overlap, drive reference, inactive channel terminations and numerical error budgets before solving. Preserve the untreated baseline, each isolated change and the combined design. Use the [line model](08-transmission-line-design.md) within its validated range for rapid screening.

## M3E · Cavity pressure and standing waves

Screen proportions using rigid rectangular modes. For lengths Lx, Ly, Lz and sound speed c, use f = (c/2) √[(i/Lx)² + (j/Ly)² + (k/Lz)²] in Hz for nonnegative integer indices excluding the all-zero case. Classify axial, tangential and oblique modes by the number of nonzero indices.

Compare parallel and nonparallel walls, driver offsets, partitions and folds. Use 3D acoustic finite elements for shortlisted geometries. Solve both natural modes and driven complex pressure (Pa RMS). Map nodes, antinodes and area-integrated rear forces (N) on diaphragms. Compare rigid and moving boundaries to trace resonances through cones, passive radiators and openings. Report peak frequencies, response ripple and burst decay in ms and cycles. Leave decay unknown without validated losses.

## M3F · Bracing and radiated vibration

Vary panel thickness, material, laminate layers, brace topology, position, thickness and cutout shape. Record density (kg/m³), elastic properties (Pa for moduli), loss factors, joint stiffness and support conditions. Apply distributed cavity pressure and driver frame reactions with their relative phase. Solve structural modes and forced normal velocity (m/s RMS) on panels, dividers and mounts.

Pass exterior panel motion to the radiation model. Compare panel-only pressure and the change in summed pressure with a rigid-shell control. Report mass, lost air volume and fabrication cost alongside vibration. Recheck passage restrictions and acoustic modes after moving braces.

## M3G · Absorption in each chamber

Compare untreated, wall-lined and distributed fill cases across all loading types. Vary material, coverage, position, thickness (m), air gap (m), installed mass (kg) and density (kg/m³). Use measured frequency-dependent impedance or validated porous models with installed flow resistivity (Pa·s/m²) and documented sample variation. Keep airflow paths and moving parts clear.

Compare tuning, electrical impedance, modal decay, leakage and output at equal drive. Track extra drive needed at matched output. Count porous losses once across the section and 3D models. Keep structural damping separate from air absorption.

## M3H · Ports and line outlets

Vary duct length, area profile, inlet and outlet flares, position, orientation and distance to walls, braces and lining. Track end corrections and radiation reference planes. Compare tuning, duct resonances, midrange leakage, complex volume flow (m³/s RMS) and peak air speed (m/s) versus frequency and drive. Distinguish section-average speed from local maxima. For sinusoidal uniform flow the peak speed is √2 |U|/S for RMS flow U and clear area S.

Flag constrictions and unsupported drive levels. Linear flow estimates cannot establish turbulence, audible chuffing or compression. If [measurements](05-verification-plan.md) leave an unresolved issue, revisit the affected geometry with transient CFD. Record inlet waveform, outlet boundaries, turbulence assumptions, pressure drop (Pa), separation and velocity histories. Validate any noise or compression prediction separately. Mark this stage inapplicable to cabinets without an acoustic opening.

## M3I · Partitions and isolation

Compare shared and divided volumes, midrange chamber geometry and treatment, seal leakage, partition stiffness and driver mounting. Include electronics mounts and penetrations where present. Drive each source separately. Save complex chamber pressure ratios, passive diaphragm motion and mount acceleration (m/s²) per terminal volt. Identify reference probes and flag ratios near the reference noise floor or a pressure null.

Compare ideal sealed rigid partitions, a known leak with rigid walls, sealed flexible walls and the combined assembly. Separate airborne leakage from structure-borne transfer. Retain exterior acoustic coupling in the final system comparison.

## M3J · Combined optimisation and M4 handoff

1. Screen a broad local parameter set with inexpensive models. Record ranges, seed, search budget, stopping rule and rejected cases. Retain competing designs across output, ripple, decay, unwanted radiation, flow risk, size, mass and cost. Keep candidates whose order could change under uncertainty.
2. Rebuild finalists and jointly solve electrical drive, diaphragm motion, air pressure and structural motion. Exchange equal and opposite interface forces and enforce consistent normal velocities. Check power balance and convergence of the coupled solution. Recompute excursion, electrical demand and delay. Compare with isolated changes to identify interactions.
3. Export tagged meshes, coordinates, outward normals, complex surface velocities and opening flows per driven channel with common phase, timing and frequency references. In M4 use verified exterior boundary elements to compute separate and coherently summed pressures. Represent each opening once. Replace approximate radiation loads with the exterior loads at the same planes and iterate to convergence.
4. Repeat the size and output comparison with the updated loads. Check sensitivity to material and build variation and evaluate withheld configurations. Return changed rankings to the design record. Keep unresolved risks visible through M8 and freeze predictions before M9.

## Evidence before scaling up

Run small local fixtures for every solver. Use independent references and refine each relevant discretisation separately.

| Stage | Independent check | Refinement |
|---|---|---|
| M3E | Rectangular mode frequencies and driven uniform duct solution | Air mesh and frequency spacing near peaks |
| M3F | Simply supported thin plate modes and forced response | Panel mesh, joint resolution and retained modes |
| M3G | Independent impedance tube data for an installed sample | Layer resolution and frequency spacing |
| M3H | Uniform duct impedance and measured tuning. For CFD use analytic laminar pipe flow and a separate measured oscillatory fixture | Duct sections, near-wall mesh, time step and simulated cycles |
| M3I | Isolated rigid cavities with zero internal transfer and two lumped cavities joined by a known acoustic resistance | Leak representation, interface mesh and frequency spacing |
| M3J | Sealed compliance limit, independent baffled piston radiation and exhaustive search on a small design grid | Coupling tolerance, exterior mesh, frequency grid and search density |

Apply the [run manifest and numerical checks](04-simulation-methodology.md) to each run. Include geometry, material maps, contacts, seals, interface mappings and solver settings in cache keys. Preserve raw complex fields and time histories outside Git with checksums. Declare observable-specific tolerances before testing where wave criteria do not apply. Keep unverified results exploratory.

Test invalid units, nonfinite inputs, missing frequency bins, unintended open boundaries, blocked ducts, overlapping solids, reversed interface signs and failed convergence. Reject invalid runs before ranking. Leave unsupported inputs unknown and withhold decisions they could change. Follow the [local compute policy](06-cloud-computing.md).
