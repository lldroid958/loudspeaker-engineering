# 07 · Development roadmap

Advance on evidence. M0 is under review. M1–M10 are planned.

| Stage | Exit evidence |
|---|---|
| M0 | Review objectives, methods, open constraints and acceptance register |
| M1 | Run local analytic fixtures, manifest round trip, cache invalidation and failure tests offline |
| M2 | Import sourced driver records and reproduce measured impedance on a held-out sample |
| M3A | Compare four loading types at equal constraints. Verify tuning against independent references and retain baseline predictions and rejection reasons. |
| M3B | Optimize line length, taper, driver positions and damping. Demonstrate section and frequency convergence. |
| M3C | Generate buildable folds. Recheck volumes, clearances and acoustic predictions against the straight model and an independent fold reference. |
| M3D | Compare feasible loadings across all size scenarios. Retain the smallest viable and highest predicted headroom layouts plus alternatives where uncertainty could change the ranking. |
| M3E | Map cavity modes, decay and rear pressure transfer through diaphragms and openings against a rectangular reference. |
| M3F | Compare brace layouts, panels and materials using forced vibration and predicted radiated sound. |
| M3G | Compare installed absorption treatments in every chamber against untreated controls. |
| M3H | Screen port and line outlet tuning, velocity and leakage. Record flow risks and triggers for measured follow-up and selective CFD. |
| M3I | Compare partitions and mounting schemes using acoustic and mechanical transfer between compartments. |
| M3J | Recheck coupled finalists against CAD, limits and tolerances. Pass geometry and complex surface motion to M4 with unresolved risks. |
| M4 | Generate baffle meshes, reproduce reference radiation and demonstrate refinement across crossover bands |
| M5 | Demonstrate batch dry run, retry and cleanup. Require measured cost and accuracy before adopting a cloud backend. |
| M6 | Compare optimized crossover with baseline on unseen directions and verify time-domain response |
| M7 | Identify limiting mechanical and thermal cases. Record uncharacterised nonlinear parameters explicitly. |
| M8 | Review candidate trade-offs, predicted tolerance sensitivity, CAD fit, BOM and remaining measurement risks |
| M9 | Build one modular prototype, correlate measurements, revise the model and repeat on a withheld configuration |
| M10 | Validate the final pair against A01–A09 and publish evidence with exceptions and comparison limits |

M3 follows the [line study](08-transmission-line-design.md), [design scenarios](../designs/reference-monitor-01/README.md) and [enclosure study](09-enclosure-design.md). If no fold fits, document the constraint and continue M3D with the remaining options. If none qualify, review constraints before M4. Keep M3 local under the [compute policy](06-cloud-computing.md).

M4 returns summed exterior responses and revised radiation loads to M3J. Repeat affected stages if the loading or ranking changes beyond numerical uncertainty. M8 reviews residual risks before prototype selection. M9 repeats the [enclosure diagnostics](05-verification-plan.md) on a withheld configuration.

## Measurement backlog

Use the measurement gallery in [Erin’s Audio Corner’s Totem Kin One review](https://erinsaudiocorner.com/reviews/totem_kin_one.html) as a checklist. Several tiles are reference previews. The proposed studies below use our own protocols and carry no Totem performance targets.

### Priority comparisons for finalists

At M6–M7, compare candidates at matched acoustic levels with the intended EQ and protection active. At M8, report the worst bands, limiting mechanisms and unknowns alongside size and cost. Freeze predictions before M9 and repeat the same stimuli on the prototype under the [verification plan](05-verification-plan.md).

| Open task | Simulation and measurement deliverable |
|---|---|
| Harmonic distortion | Plot H2–H5 and THD versus frequency at several levels including the A05 condition. Identify which orders rise first as drive increases. Keep exploratory levels separate from A05 scoring. |
| Multitone distortion | Drive simultaneous tones on exact FFT bins with reserved empty bins. Plot residual pressure in those bins by band in dB SPL and relative to driven tones in the same band (dB). Measure chain distortion, noise and leakage first. Products landing on driven bins remain unresolved. |
| Dynamic range | Overlay gain-normalized short sweeps at increasing input levels to show where output stops tracking drive. Plot maximum clean SPL by third octave and the limiting cause. For usable range subtract the same-band noise floor at fixed gain using matched weighting and detector. Keep A07 broadband peaks and A09 A-weighted noise separate. |
| Multitone compression | Repeat the same multitone waveform at stepped gains. For each driven tone plot output change minus input change in dB relative to the low-level run. Negative values indicate compression. Compare cold, warmed and recovered states and log limiter activity. Retain A06 as the separate sweep test. |
| Burst decay | Simulate and record tapered tone bursts across the passband, zooming in on enclosure resonances and crossovers. Plot residual level relative to steady output against time from burst end in ms and cycles. Align for propagation and system delay. Mark the noise floor and reflection-free window. |

Before comparing runs, freeze the frequency grid, tone amplitudes and phases, crest factor, level sequence, burst envelope, analysis windows, warm-up and recovery times. Save the stimulus, synchronized raw waveforms, complex spectra and calibration with the [run manifest](04-simulation-methodology.md). Verify analysis locally with a linear gain, a known polynomial nonlinearity and a resonator with analytic decay. Refine sample rate and record length and test rejection of incomplete grids.

Use linear responses for small-signal decay. Distortion and compression predictions need characterized nonlinear, thermal and protection behavior over the tested range. Leave unsupported results unknown. Agree on clean-output stopping criteria, usable bands and new limits before scoring. Document the rationale and previous outcomes for any threshold change. A01–A09 remain unchanged.

### Other gallery measurements

- [ ] M4/M6 — Predict the [section 10](10-perceptual-transparency.md) CTA-2034-B curves, temporal response and crossover lobing. Retain horizontal and vertical SPL, polar plots, directivity contours and 3D radiation alongside A04.
- [ ] M9/M10 — Correlate temporal, spatial and integration predictions, complete the A04 spatial report and run controlled stereo trials on the final pair.
- [ ] M2/M7 — Compare impedance magnitude and phase with measurements. Evaluate equivalent peak dissipation resistance (EPDR) at each applicable amplifier load and record the load configuration.
- [ ] M6/M9 — Compare group delay and step response from time-referenced impulse responses. Preserve absolute delay and document any removed offset separately from A08 digital latency.

## First implementation PR

Build a dependency-light Python fixture for a synthetic sealed box and coherent two-source summation. Include a unit conversion failure, zero-volume rejection, reversed polarity and delayed-source tests. Demonstrate the [analytic values](03-acoustic-theory.md) through an independent computation. Save one reproducible manifest. No commercial driver purchase or cloud job is needed.
