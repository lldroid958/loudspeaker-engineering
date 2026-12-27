# 01 · Design objectives

Design for critical listening at a mixing desk. Use 1.5 m as the initial listening distance and check 1 and 2 m. Compare one cabinet at a time before pair tests. Preserve neutral response, stable imaging and clean dynamics as level increases. Evaluate the extra space and cost of each improvement.

## Manufacturer benchmark

The [PMC6-2 product page](https://pmc-speakers.com/studio/pmc-6-2/) and [studio guide](https://pmc-speakers.com/wp-content/uploads/2021/09/Studio-Range-User-Guide.pdf#page=48) describe two 150 mm woofers, 55 mm dome midrange, 27 mm tweeter and transmission-line loading. Published figures are reference data only.

| Quantity | PMC rating | Interpretation |
|---|---|---|
| Band edges | 33 Hz and 25 kHz at -3 dB | On axis at 1 m in full space. Passband ripple remains unknown. |
| Continuous / peak | 109 / 121 dB at 1 m | Half-space figures based on broadband pink noise, 12 dB crest factor, two hours. PMC describes a 3 dB adjustment from full space. |
| Distortion, compression and polar response | Unverified here | Obtain matched measurements before claiming parity. |

A 121 dB broadband peak gives no 33 Hz output guarantee. Retain separate third-octave maximum clean level curves. Do not apply the vendor correction to other tests by default.

## Proposed acceptance thresholds

Compare finalists for low harmonic and multitone distortion, minimal multitone compression, wide usable dynamic range and rapid burst decay. Use the [measurement backlog](07-roadmap.md) to track these trade-offs across frequency and drive level. Keep new metrics exploratory until their protocols and limits are reviewed.

Use the [test protocol](05-verification-plan.md). These are engineering proposals for the first prototype. All evidence is pending.

| ID | Quantity | Proposed criterion |
|---|---|---|
| A01 | Band edges | Lower edge ≤33 Hz, upper ≥25 kHz. Stretch LF goal ≤30 Hz. |
| A02 | On-axis response | Within ±1 dB from 100 Hz to 16 kHz |
| A03 | Pair matching | Absolute left/right difference ≤0.5 dB from 100 Hz to 16 kHz |
| A04 | Coverage and directivity | Across ±60° horizontal and ±20° vertical, adjacent third-octave change in normalized level ≤3 dB from 500 Hz to 10 kHz. Report beamwidth and require the [full CTA-2034-B spatial report](10-perceptual-transparency.md). |
| A05 | THD at 96 dB SPL | <1% from 40 to below 100 Hz and <0.3% from 100 Hz to 10 kHz |
| A06 | Compression | Absolute change <1 dB after gain normalization at 102 versus 86 dB from 100 Hz to 10 kHz |
| A07 | Headroom | Target 109 dB continuous and 121 dB peak or greater under a matched PMC protocol |
| A08 | Tracking latency | <1 ms digital input to DAC output at 96 kHz, excluding network buffering |
| A09 | Self-noise | <10 dBA at 1 m, active with terminated analogue input at reference gain |

Prioritize protection limits and clean output over a deeper EQ-assisted cutoff. Keep volume, mass, component cost and placement visible in each trade study. The maximum footprint, budget, mounting orientation and target sustained desk level remain open. Freeze them before ordering parts.
