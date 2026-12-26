# Proposed M2 impedance limits

These are proposed screening limits for the free-air model before enclosure comparisons. There is no previous measured score. Freeze the source parameters, drive, grid and limits before opening the held-out sweep. Use the full declared common validity band, including both sides of the resonance. A proposed initial band is 20–120 Hz for a woofer with resonance inside that range. Require measured points at or bracketing 33, 40, 63 and 100 Hz. Use the native grid with spacing at most 1 Hz and at least ten intervals across the predicted motional half-power bandwidth Rms/(2π Mms). If coverage is inadequate, record an inconclusive result.

For each point compute e = |Zpred − Zmeas| / |Zmeas| from the complex values. Require both limits across all points, including the resonance.

| Metric | Proposed upper limit | Rationale |
|---|---:|---|
| RMS of e | 5% | Budget for typical complex error across the sweep. Equal point weights assume approximately uniform linear frequency spacing. |
| Maximum e | 9% | Cap local errors in the predicted amplifier current at approximately 10% for fixed voltage. |

For the same terminal voltage, |Ipred − Imeas| / |Imeas| = |Zpred − Zmeas| / |Zpred| ≤ e/(1 − e) when e < 1. The 9% limit gives a 9.89% current bound. With that pointwise cap, the 5% RMS limit bounds RMS relative current error by 5.50%. These are proposed engineering budgets for screening. The 5% tuning investigation threshold in the [verification plan](../docs/05-verification-plan.md) concerns frequency. Report peak frequency and height separately. A frequency shift can produce substantial complex error on a steep resonance flank.

Report the existing RMS and maximum residual in ohms alongside the normalized metrics, the worst frequency and the full complex trace. Use the upper uncertainty bound for both scores. For a documented complex measurement error radius u in ohms, a conservative pointwise upper bound is (|Zpred − Zmeas| + u)/(|Zmeas| − u) for u < |Zmeas|. Include calibration and relative phase uncertainty. Report parameter uncertainty separately and evaluate any documented joint parameter ranges without tuning to the sample. If uncertainty is missing, the denominator is nonpositive or the interval spans a limit, mark the result inconclusive. A lower bound above either limit indicates failure. These proposals require review before use as gates.

## Independent lab search

The strongest lead is Vance Dickason’s [Voice Coil Test Bench report on the Wavecor WF165TU01](https://audioxpress.com/article/test-bench-wavecor-wf165tu01-oem-car-audio-aluminum-cone-woofer) dated 11 March 2026. The report identifies two units, rigid free-air mounting, a LinearX LMS analyzer and a Physical LAB IMP Box. It describes voltage and current sweeps and LEAP-derived phase. Figure 1 shows impedance at 1 V. Table 1 includes parameters derived from the tests. The public article provides neither a sample-specific complex export nor a measurement uncertainty budget. The publisher reserves rights. No permission for reuse of the underlying trace was verified.

For a holdout, request the Sample 2 free-air sweep at 1 V with its device ID, voltage convention, temperature, native frequency grid, complex voltage and current or calibrated complex impedance, phase reference, calibration and uncertainty. Confirm the phase derivation and permission for local analysis and reporting. Freeze a separate [Wavecor manufacturer record](https://www.wavecor.com/html/wf165tu01.html) only after confirming its revision, drive, validity and independence from Sample 2. Exclude the lab’s fitted parameters from the prediction. If the lab grid is logarithmic, revise the RMS weighting proposal before scoring. No request has been sent.

The [Dayton 8MB200N-8 Test Bench report](https://audioxpress.com/article/test-bench-the-8mb200n-8-midbass-from-dayton-audio-s-pro-sound-odeum-product-line) has the same export gap. [HiFiCompass](https://hificompass.com/en/speakers/measurements/purifi/purifi-ptt65m08-nfa-01a) lists no ZMA download for the Purifi PTT6.5M08-NFA-01A. [Speakerbench](https://speakerbench.com/manual/) offers an unweighted ZMA for testing its app, but the accompanying fit uses that sweep. The manual provides no independent held-out unit for that fit.

The [exploratory Purifi study](M2-sensitivity.md) reports frequency-weighted relative RMS and maximum sampled error. The proposed limits remain 5% and 9%. The study uses a logarithmic grid with insufficient resolution for the proposed formal check. Uncertainty scoring and independent holdout evidence remain pending.
