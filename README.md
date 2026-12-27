# Loudspeaker engineering

Design and evaluate an active three-way studio monitor against the PMC6-2. The first decision is how much additional cabinet volume buys useful clean bass output while preserving consistent coverage at the desk.

**M0 · Specification for review.** No drivers selected, hardware built, cloud resources deployed or acoustic results claimed.

## Review order

1. [Design objectives and benchmark](docs/01-design-objectives.md)
2. [System architecture](docs/02-system-architecture.md)
3. [Acoustic conventions and analytic checks](docs/03-acoustic-theory.md)
4. [Python simulation methodology](docs/04-simulation-methodology.md)
5. [Verification and acceptance](docs/05-verification-plan.md)
6. [On-demand compute](docs/06-cloud-computing.md)
7. [Development roadmap](docs/07-roadmap.md)
8. [Transmission line design and validation](docs/08-transmission-line-design.md)
9. [Internal enclosure design and coupled simulation](docs/09-enclosure-design.md)
10. [Perceptual Transparency and Spatial Performance](docs/10-perceptual-transparency.md)

Start with the [first comparison](designs/reference-monitor-01/README.md). Record evidence in the [acceptance register](verification/acceptance.csv). Follow [engineering rules](AGENTS.md). Check the document links and register locally with Python 3.10 or later.

    python verification/check_spec.py

This check covers specification consistency only. The first numerical tests belong to M1.
