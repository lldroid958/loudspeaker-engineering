# M2 validation questions

The formal holdout is pending. The [proposed limits](M2-limits.md) remain 5% RMS and 9% maximum relative complex error. The options below are for review. The [Purifi sensitivity study](M2-sensitivity.md) uses the same sweep to select diagnostic perturbations and evaluate them.

## What should the test establish?

For a model check, characterize one unit independently and reserve a fresh sweep of that unit under matched conditions. For a cross-unit prediction, freeze the nominal parameters before examining a separate unit. One comparison combines model error, production spread and test conditions. It cannot estimate yield. Report the discrepancy and any documented production range. Reserve a formal verdict for evidence with adequate uncertainty bounds.

The limits are sensitive to small resonance shifts. In a synthetic check using [SB17NBAC35-8 nominal values](https://sbacoustics.com/product/6in-sb17nbac35-8/), changing only compliance to raise Fs by 2% gave 4.48% RMS and 14.39% maximum error across 20–120 Hz at 0.5 Hz spacing. Both curves used the same model. [Klippel AN 42](https://www.klippel.de/wp-content/uploads/2012/04/AN_42_Tolerances_of_Resonance_Frequency_fs.pdf) reports an inter-unit interval of ±6.88% for twelve 6.5-inch, 8 Ω woofers under its test conditions. That interval belongs to the tested group. Applying it to another driver or estimating a pass rate requires additional evidence.

## Measurement and scoring

- **Drive and conditioning.** Log sweep RMS voltage, mounting, break-in, rest time and temperature. Check linearity before comparing different drive levels. On one SEAS W18NX003, [HiFiCompass](https://hificompass.com/en/reviews/seas-excel-6-w18nx003-e0096-08-midwoofer-review) reported 47 Hz at 0.1 V and 35 Hz at 2 V. Treat an unknown sweep voltage as unknown even when the acoustic test or break-in voltage is documented.
- **Phase and calibration.** Verify the voltage reference and phase sign from instrument documentation or a known reactive load. At mechanical resonance the coil still contributes +jωLe, so a zero phase crossing is optional. Preserve complex data and record lead compensation, gain and phase uncertainty.
- **Grid.** Consider allowing logarithmic spacing when both resonance flanks are resolved and the predicted motional bandwidth spans at least ten intervals. Agree on weighting before scoring. Frequency-weighted RMS avoids giving extra weight to densely sampled low frequencies. It cannot recover a peak between bins. The current 1 Hz proposal still applies to formal review.
- **Provenance.** Record sample identity, source revision, validity, calibration and reuse terms. Missing datasheet uncertainty permits exploratory reporting with an explicit caveat. Keep third-party raw files local and verify permissions before redistribution.

## Consequences for later simulations

M3 can compare enclosure choices with documented nominal parameters and sensitivity ranges. Flag rankings that reverse under plausible perturbations. Keep assumed ranges separate from measured production distributions. For M4–M6, obtain acoustic and directional evidence across the crossover. For M7, verify current and heating at the relevant drive and check cone motion independently. A free-air low-level result cannot establish high-level headroom.

The model has an exact ambiguity. For positive k, multiplying Bl by k, Mms and Rms by k², and Cms by 1/k² leaves terminal impedance unchanged at every frequency. At fixed terminal voltage the cone velocity and excursion scale by 1/k. Use an independent displacement or acoustic measurement before relying on excursion estimates for selection. The constant-inductance approximation also merits review if phase error grows above resonance.
