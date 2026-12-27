# 08 · Transmission line design and validation

Can a folded path increase usable low-frequency output within a given cabinet? Compare the sum of the front radiation and line output with the other [loading options](02-system-architecture.md). A strong mouth resonance can coincide with cancellation at the listener. Keep the individual responses and their relative phase visible.

## M3A · Establish a baseline

Start with a straight, uniform tube and the [closed-open reference](03-acoustic-theory.md). Use the same driver samples, amplifier limits, protection settings, reference distance and frequency grid across loadings. Record uncorrected responses before applying any candidate-specific EQ. Include filter gain in electrical and excursion demand. Compare at equal voltage and again at equal summed pressure.

## M3B · Tune the acoustic path

Represent each uniform section by length l (m), clear area S (m²), complex propagation constant γ (1/m) and characteristic impedance Zc (Pa·s/m³). For pressure p (Pa RMS) and volume flow U (m³/s RMS) positive downstream, propagate from outlet to inlet.

~~~text
[p_in]   [cosh(γl)      Zc sinh(γl)] [p_out]
[U_in] = [sinh(γl)/Zc   cosh(γl)   ] [U_out]
~~~

In lossless air use γ = jk and Zc = ρc/S. Enforce pressure continuity and flow conservation at ideal junctions. Add signed rear cone flow at each driver tap, opposite the forward cone flow. Solve the shared pressure load with the driver electrical and mechanical equations. At the mouth impose p = Zrad U using a documented radiation impedance and reference plane. Count end correction once.

1. Sweep length, inlet and outlet area, taper profile and driver tap distances. Split sections at all discontinuities. Refine smooth tapers by subdivision.
2. Vary lining position, thickness (m) and material. Record installed density (kg/m³), flow resistivity (Pa·s/m²) where applicable, source, sample variation and valid frequency range. Use measured or validated effective γ and Zc for the installed section. Avoid counting porous material as both a rigid obstruction and a distributed loss. Keep unknown losses explicit.
3. Compare the first resonance, unwanted higher modes, impedance, excursion and summed response. Track mouth mean particle velocity U/S and local constrictions. Vary exit area, flare and vanes. Validate airflow noise on hardware.

Use the plane-wave approximation below the first transverse mode and within the validated range of the loss model. Flag abrupt expansions, tight bends and nearby sources for higher-dimensional checks. Exclude unsupported frequency ranges from claims.

## M3C · Turn the path into a cabinet

Generate straight runs joined by bends inside the usable shell. Vary fold count, bend radius, divider spacing and outlet location. Export a dimensioned section, centreline, area versus distance and material schedule for each candidate. Reject intersections, blocked passages, unbuildable joints and driver or service clearance violations. Record the offending dimension.

Integrate S(s) ds along the path, including bends once. Reconcile the resulting volume with CAD solids and cavities using a declared geometric tolerance. Account separately for porous lining and its acoustic model. Recompute the section model from the built geometry. Compare with the unfolded path at matched length and area profile. A one-dimensional model with identical sections cannot distinguish folds. Check shortlisted bends against an independently refined 3D acoustic solution or a measured duct fixture before ranking their acoustic effects.

## M3D · Decide what extra space buys

Use the [design scenarios](../designs/reference-monitor-01/README.md). Retain feasible alternatives from M3A. Report the limiting mechanism at each frequency, response ripple, delay, volume, mass and cost. Show sensitivity to build tolerances and material uncertainty. Leave ranking unresolved where missing limits could change the outcome.

## Evidence required before a sweep

- Verify the uniform input impedance, odd modes and split-section equivalence. Check a matched load Zrad = Zc gives Zin = Zc at every frequency. Test rear polarity with the coherent cancellation fixture.
- Double section counts twice and independently refine the frequency grid around peaks and dips. Compare on shared points and track movement of extrema. Apply the [numerical gates and manifest](04-simulation-methodology.md) to every solver, with an independent reference and mesh refinement for any 3D model.
- Exercise zero area, invalid lengths, mixed units, nonfinite inputs, missing bins, nonconvergence and impossible folds. Save failures separately. Run small local cases before any optimization.
- Freeze predictions for [prototype correlation](05-verification-plan.md). Simulated displacement limits alone cannot establish clean SPL, distortion or parity with another monitor.
