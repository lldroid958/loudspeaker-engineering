# Purifi PTT5.25M08-NAA-05 · M2 sensitivity

The full damping change accounts for most of the reduction in weighted relative mean square in these scenarios. The full resonance shift helps much less and adds little at the higher damping. The formal holdout remains pending.

| Scenario | Fs (Hz) | Rms (N·s/m) | Weighted relative RMS | Maximum relative | Weighted RMS (Ω) | Relative mean-square reduction |
|---|---:|---:|---:|---:|---:|---:|
| Frozen | 40.483 | 0.680 | 14.01% | 47.87% | 11.15 | 0% |
| Fs only | 41.720 | 0.680 | 13.04% | 42.41% | 10.37 | 13.40% |
| Damping only | 40.483 | 1.025 | 9.41% | 18.04% | 5.05 | 54.88% |
| Both | 41.720 | 1.025 | 9.40% | 16.67% | 4.78 | 55.01% |
| Lowest RMS among 25 trials | 41.101 | 0.938 | 7.27% | 10.86% | 3.09 | 73.09% |

The reduction is 100 × (1 − (trial RMS / frozen RMS)²). The separate reductions overlap. At the higher damping, the full Fs shift adds 0.13 percentage points of baseline mean-square reduction. The combined change reduces absolute mean square by 81.61%. The two metrics weight the high-impedance peak differently. The lowest RMS trial is a descriptive grid result. No trial reached both proposed limits of 5% and 9%.

## Method

The [Purifi datasheet v1.00, January 2026](https://hificompass.com/sites/default/files/documents/ptt5.25m08-naa-05_data_sheet.pdf) supplies Re 6.3 Ω, Le 0.35 mH at 1 kHz and zero offset, Bl 9.5 N/A, Mms 16.8 g, Cms 0.920 mm/N and Rms 0.680 N·s/m. The model treats Le as constant. The [HiFiCompass review](https://hificompass.com/en/reviews/purifi-ptt525m08-naa-05-525-alu-cone-midrange-driver) reports 30 minutes of break-in at 12 V and 42 Hz. That voltage describes conditioning. The [HiFiCompass archive](https://hificompass.com/sites/default/files/ptt5.25m08-naa-05_frd_zma.zip) WT3 header gives Fs 41.72 Hz and Qms 4.298. Holding Mms at 16.8 g gives Rms = 2π Fs Mms / Qms = 1.02463 N·s/m. This estimate uses the same sweep and assumes the nominal mass. The full Fs change uses Cms = 1/(Mms (2π Fs)²), changing compliance from 0.920 to 0.86625 mm/N. The frozen model uses the 40.483 Hz implied by its mass and compliance. The datasheet lists 41 Hz. Re, Le and Bl stay fixed.

The 5 × 5 grid steps each of Fs and Rms independently through 0%, 25%, 50%, 75% and 100% of the endpoint changes. These are assumed scenarios with unknown uncertainty. The data cannot identify a physical cause or establish a production distribution. The model assumes linear free-air behavior, constant coil inductance and exp(+jωt) with terminal voltage at time zero. Sweep drive, calibration, phase reference and sample identity remain unverified.

Every trial uses the original 62 points from 20.159 to 117.377 Hz, with no interpolation. The RMS integrates squared residual magnitude by trapezoids in Hz, normalized by sampled span. Relative errors divide by measured magnitude. The inferred 1/24-octave grid provides about 5.5 intervals across the nominal 6.44 Hz motional bandwidth, short of the proposed ten. The sampled maximum can miss a larger error. The frozen prediction peaks at 138.84 Ω at 40.317 Hz and the file peaks at 98.22 Ω at 41.499 Hz. The 0.1% Fs consistency flag was triggered by the rounded nominal inputs.

## Reproduction and evidence

Run `python verification/m2_sensitivity.py` from the repository root with the local inputs below. The [script](m2_sensitivity.py) checks the hashes of those files and the model before computing the scenarios. The original prediction matched exactly at all 62 bins. An independent parallel RLC calculation checked every prediction within 1e-10 Ω. Midpoint weighting checked the RMS within 1e-12. The script writes a new run directory under `runs/m2-sensitivity`.

The original study ran on 26 December 2026 UTC. The following paths are relative to the repository root. The third-party sweep and generated files are local.

| File | SHA-256 |
|---|---|
| `artifacts/m2-exploratory/impedance.txt` | `225d02b4f462c50f2b64ab24739532b20d636708d313e81aae99fe20fa88c4fd` |
| `runs/m2-exploratory/9063834df0ef487b97126a2f9eb341ac/manifest.json` | `b9ec055d9f97fa1e8b8f14f7f6b593aef4eb79b886e869c5d29f063329815d55` |
| `runs/m2-exploratory/9063834df0ef487b97126a2f9eb341ac/raw.json` | `650dca25cd6e3fd427250f2f5014ea85875196722c7992ae74973a49892549be` |
| `runs/m2-sensitivity/3c1760b9d88f4167ad213a18fc56074c/manifest.json` | `80de556522ba0bcefbdff99505a228572fad05e822a30bacdd0038cc323eb45b` |
| `runs/m2-sensitivity/3c1760b9d88f4167ad213a18fc56074c/raw.json` | `4913dba1ed6a0cf98f3824fbe277c1f06e76c594eba3042680cdb49c84b9e137` |

The sensitivity output contains all 1,550 complex predictions and residuals. The [proposed limits](M2-limits.md) still require review for formal use. The sweep supplies both diagnostic endpoints, so the study cannot establish independent predictive accuracy.
