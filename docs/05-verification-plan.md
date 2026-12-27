# 05 · Verification and acceptance

Use the [thresholds](01-design-objectives.md) and [register](../verification/acceptance.csv). Each unit needs a serial number, calibration file, firmware and DSP preset hash, orientation, microphone position, environment, uncertainty estimate and raw recording ID. Repeat each test after repositioning. Report both results. A pass requires both results including uncertainty to fall within the limit. Mark unresolved values inconclusive.

## Measurement protocol

Calibrate the microphone and input chain before and after the session. Reference a single monitor to 1 m full space on the design axis unless specified. Use an anechoic measurement or validated near-field scan. For windowed measurements report the lowest valid frequency. Where needed merge phase-aligned cone and port measurements with diffraction correction, verifying a common overlap against a free-field reference. Retain raw data and use 1/24-octave smoothing for response scoring only.

| ID | Method |
|---|---|
| A01 | Sweep 15 Hz to 32 kHz at 96 kHz sampling with a calibrated wideband chain. Set mean 500 Hz to 2 kHz level to 86 dB on a log grid. Find first outward -3 dB crossings from the passband. |
| A02 | Use the A01 trace and reference. Record largest absolute deviation and its frequency. |
| A03 | Swap units on the same stand at identical gain and input. Compare pointwise with no separate renormalization. |
| A04 | Follow [section 10](10-perceptual-transparency.md) for full 5° polar scans, coverage scoring and mandatory CTA-2034-B curves. Inspect full spherical data before reporting independently integrated sound power. |
| A05 | Use stepped sines at 1/12 octave, setting the fundamental to 96 dB at each step. Capture at 192 kHz with a chain calibrated through 50 kHz. Divide root-sum-square pressure of harmonics 2–5 by fundamental. Report noise floor and each harmonic. |
| A06 | Measure identical sweeps at fixed gains 16 dB apart, referenced to 86 and 102 dB at 1 kHz. Subtract 16 dB from the higher trace and compare pointwise. Log limiter action. |
| A07 | Confirm source spectrum, crest factor, duration, RMS and peak detector, geometry and half-space conversion before comparison. Log temperatures, limiting and drift. Keep pending if test equivalence cannot be established. |
| A08 | Measure synchronized digital stimulus to DAC impulse delay with calibrated capture delay removed. Repeat 20 cold starts and score the maximum. Include processing buffers and converter filters. Report network delay separately. |
| A09 | Measure 60 s A-weighted equivalent level at reference gain (+4 dBu for 98 dB SPL at 1 m at 1 kHz), input terminated and auto-mute disabled. Require combined room and instrument floor ≥10 dB below the limit or report an upper bound. |

Complete the temporal, spatial, integration and controlled stereo benchmarks in [Perceptual Transparency and Spatial Performance](10-perceptual-transparency.md).

## Transmission line correlation

For a [folded line](08-transmission-line-design.md), capture terminal impedance and phase-referenced near-field sweeps at each cone and the mouth, first per channel and then together. Preserve the inactive channel's electrical termination from the model. Compare predicted resonance frequencies, mouth output and cancellation dips with measurements before changing EQ. Record lining placement and check for leaks. Change one removable lining or fold detail for a held-out comparison under the correlation rules below.

Use the full system for A01 and A02. Check mouth noise and compression separately at the bass study frequencies. Keep these diagnostics distinct from A05 and A06 within their specified bands and from the broadband A07 test.

## M9 · Internal enclosure diagnostics

Freeze the [M3E–M3J predictions](09-enclosure-design.md), probe coordinates, sensor loading, drive levels, electrical terminations and comparison bands. With one channel driven at a time and then all together, record synchronized terminal voltage and current, internal pressures, panel and mount acceleration, cone and opening near fields and exterior pressure. Seal probe entries. Record channel delays, sensor noise floors and calibration uncertainty.

Compare mode frequencies, spatial patterns, burst decay, panel velocity, chamber transfer and exterior response before EQ. For openings, measure flow where calibrated instrumentation permits, noise spectra and gain-normalized compression versus drive. Log air temperature, limiter state and thermal drift. Revisit M3H if unexplained flow effects remain.

Change one removable brace, lining region or partition seal at a time. Record displaced volume and repeat on a withheld configuration after model fitting. Report residuals and unresolved mechanisms separately from A01–A09. These diagnostics introduce no new acceptance thresholds.

## Progression and correlation

- Verify polarity, impedance and transfer functions at low level. Check protection on dummy loads before increasing drive. Use remote monitoring for high-level runs. Abort on clipping, unexpected noise, invalid sensors or any component limit.
- Freeze predictions before measuring the prototype. Compare impedance peaks, LF tuning, axial trace and 15°, 30°, 45° and 60° off-axis traces. Investigate tuning errors above 5% or response errors above 2 dB over a third octave. Retest revised models on a held-out unit or geometry.
- Compare with a physical PMC6-2 using identical placement, processing and calibrated levels. Include randomized, level-matched listening for vocal imaging, bass decay and mix translation. Record preference separately from objective results. Restrict claims to measured conditions.
- For each result store a manifest URI, checksum, actual value, uncertainty and review date in the evidence record. Reopen affected rows after changes to geometry, components, firmware or calibration.
