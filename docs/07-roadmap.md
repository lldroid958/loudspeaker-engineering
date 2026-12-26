# 07 · Development roadmap

Advance on evidence. M0 is under review. M1–M10 are planned.

| Stage | Exit evidence |
|---|---|
| M0 | Review objectives, methods, open constraints and acceptance register |
| M1 | Run local analytic fixtures, manifest round trip, cache invalidation and failure tests offline |
| M2 | Import sourced driver records and reproduce measured impedance on a held-out sample |
| M3 | Compare four loading types under equal constraints and verify tuning against independent references |
| M4 | Generate baffle meshes, reproduce reference radiation and demonstrate refinement across crossover bands |
| M5 | Demonstrate batch dry run, retry and cleanup. Require measured cost and accuracy before adopting a cloud backend. |
| M6 | Compare optimized crossover with baseline on unseen directions and verify time-domain response |
| M7 | Identify limiting mechanical and thermal cases. Record uncharacterised nonlinear parameters explicitly. |
| M8 | Review candidate trade-offs, predicted tolerance sensitivity, CAD fit, BOM and remaining measurement risks |
| M9 | Build one modular prototype, correlate measurements, revise the model and repeat on a withheld configuration |
| M10 | Validate the final pair against A01–A09 and publish evidence with exceptions and comparison limits |

## First implementation PR

Build a dependency-light Python fixture for a synthetic sealed box and coherent two-source summation. Include a unit conversion failure, zero-volume rejection, reversed polarity and delayed-source tests. Demonstrate the [analytic values](03-acoustic-theory.md) through an independent computation. Save one reproducible manifest. No commercial driver purchase or cloud job is needed.
