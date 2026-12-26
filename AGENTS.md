# Engineering rules

- Read the affected specification and acceptance rows before editing. Preserve existing work. Keep product choices in designs/reference-monitor-01 and reusable models independent of that design.
- Record provenance, units, parameter uncertainty and validity range. Missing inputs stay unknown. Reject nonfinite values, inconsistent units, unconverged solves and incomplete frequency grids.
- Pair every solver with an independent reference and refinement test. Test failure paths and run small fixtures locally before expensive sweeps. Preserve raw complex data and timing references.
- Include the run manifest defined in docs/04-simulation-methodology.md. Keep large artifacts outside Git. Never commit credentials or machine-specific absolute paths.
- Separate targets, predictions and measurements. A passing numerical test cannot promote a hardware result. Document any change to a threshold with rationale and previous outcomes.
- Keep cloud execution opt-in. No billed jobs in routine tests. Follow docs/06-cloud-computing.md.
- Run python verification/check_spec.py and git diff --check. Report checks run, evidence links, limitations and unresolved decisions in each PR.
