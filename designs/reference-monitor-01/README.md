# Reference monitor 01 · First comparison

How much extra internal volume improves clean bass at a mixing desk?

Use 25, 40 and 60 L net air volumes as exploratory points. Compare two 6.5 inch and two 8 inch woofers across sealed, reflex, passive radiator and tapered line configurations. This gives 24 starting combinations before tuning. Document physically infeasible combinations. For lines integrate cross-section over path length. Count duct, radiator, driver and structural displacement separately when calculating external size.

1. Screen at equal input voltage, then at equal acoustic output. Retain the same amplifier and protection constraints. Use each driver's actual effective area and one-way excursion definition.
2. Plot per-frequency maximum predicted output, excursion, electrical demand and group delay. Identify the first active constraint at 33, 40, 63 and 100 Hz. Flag unmodelled losses and thermal effects. Reserve clean-output claims for measurements.
3. Carry forward the smallest feasible candidate and the one with greatest predicted headroom. Compare their baffle dimensions and vertical versus landscape coverage at 1, 1.5 and 2 m.
4. Record gross dimensions, mass, estimated pair cost in SGD, limiting frequencies and uncertainties. Freeze a prototype only after checking desk clearance, listening level, budget and driver availability.

## M3D · External size scenarios

Use the [PMC6-2 drawing](https://pmc-speakers.com/wp-content/uploads/2026/07/PMC-6-2-Technical-Drawing.pdf) and [studio guide](https://pmc-speakers.com/wp-content/uploads/2026/07/Studio-Range-User-Guide_6.pdf#page=48) as nominal references. Use overall depth including protrusions. The 350 mm cabinet body and 372 mm overall depth serve different purposes. Dimensional tolerances, internal geometry and actual net volume are unknown. The published 2 m effective line length is a reference only.

| Scenario | External constraint (W × H × D) | Question |
|---|---|---|
| A | Fit within 430 × 400 × 372 mm on each axis (63.984 L bounding box) | Which designs can target the benchmark within the original envelope? |
| B | Up to 79.980 L bounding volume (+25% over A) | How much additional predicted headroom is available? Try depth first, up to 465 mm at the original face size, then vary proportions. |
| C | No preset volume cap | Where do additional litres yield diminishing returns? Extend the search in documented increments and report the largest tested size and stopping reason. |

Apply these scenarios to all four loading types. The initial 25, 40 and 60 L points describe net air. Derive external dimensions for each actual layout before assigning scenarios. Count each displacement once. Record unknown fit separately from confirmed infeasibility. Expand the net volume grid for C as needed.

Follow the [folded line study](../../docs/08-transmission-line-design.md) for line candidates. Plot predicted displacement- and amplifier-limited SPL at 33, 40, 63 and 100 Hz against external litres. Report incremental dB per added litre between adjacent feasible designs on the best-output curve at each frequency. Identify changes in drivers or loading so their gains are distinguishable from a size-only comparison. For A01 retain the 33 Hz lower-edge criterion and report 30 Hz as a stretch goal. Recheck front-face changes against A04 in M4.

## M3E–M3J · Internal layout comparisons

For each shortlisted loading and size scenario, keep a rectangular, parallel-wall baseline. Compare one change at a time at matched net air volume and drive before combining changes in the [enclosure study](../../docs/09-enclosure-design.md). Repeat at matched acoustic output within common limits. Record changes in external size and reject layouts that exceed the scenario. If a matched control cannot fit, report the confounding volume change.

- Compare aspect ratios, angled walls, driver positions and, for lines, fold routing and taper. Check the bass and midrange cavities through their crossover regions.
- Compare braced sheet and damped laminate shells. Vary brace topology and cutouts alongside absorption placement in each chamber.
- Compare one shared bass space with two isolated spaces at equal total net bass volume. For independent lines include both paths and outlets. Preserve an isolated midrange and vary its chamber volume, shape and treatment where accessible. Document any fixed manufacturer back chamber.
- Compare port and line outlet locations, clearances and flare profiles where applicable. Check passive radiator clearance and motion separately. Keep electronics external for the baseline and assess isolation and displacement if moved inside.

Replot the M3D curves after coupling. Carry the smallest viable and highest predicted headroom candidates through M4, retaining alternatives if uncertainty prevents selection. Include dimensioned sections, assembly sequence, material quantities, mass, pair cost in SGD and prototype test points.

No layout, transducer, loading type or volume has been selected.
