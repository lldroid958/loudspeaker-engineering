# 02 · System architecture

## Signal path

Prototype with external multichannel conversion and amplification. Feed a common 96 kHz clock domain from a local digital source. Evaluate balanced analogue, AES3 and buffered AES67 separately. Track latency at each boundary. A network dropout should ramp to mute and recover only after stable clock lock.

Apply input trim, optional placement EQ, compensation, band splitting, per-driver delay and EQ, then protection before each DAC and amplifier. Keep placement EQ bypassed for free-field validation. Begin with four outputs per cabinet and independent woofer channels. Check polarity and gain with each driver isolated. Maintain separate low-latency tracking and optional longer FIR presets.

## Acoustic choices

| Decision | Compare | Evidence for selection |
|---|---|---|
| Bass | Dual 6.5 or 8 inch long-excursion units | Clean output at 33, 40, 63 and 100 Hz, displacement and cost |
| Loading | Sealed, vented, passive radiator, tapered line | Volume, excursion, delay, unwanted resonances and flow noise |
| Midrange | Dome or compact cone in isolated cavity | Usable bandwidth, distortion and centre spacing |
| Treble | Dome with interchangeable waveguide | Measured polar match, diffraction and maximum clean level |
| Layout | Vertical stack or landscape with central mid/HF | Lobing across listening positions, height and sight lines |
| Structure | Braced sheet stock or damped laminate | Panel velocity, acoustic leakage, mass and fabrication cost |

Start with replaceable front panels. Include cutouts, chassis clearance, bracing, electronics and port volume in the gross dimensions. Verify that calculated internal volume fits the CAD assembly.

For the [transmission line candidate](08-transmission-line-design.md), couple both woofer backs to the internal path at their actual positions. Treat the mouth as a dependent acoustic source. Pass its location, orientation and complex volume flow for each driven channel to the exterior model. Carry the other loading options through the same size and output comparison.

## Internal enclosure

Use one parametric assembly for the [enclosure study](09-enclosure-design.md), exterior radiation and fabrication checks. Identify each air space, driver face, partition, seal, brace, lining region, opening and mounting interface. Track which surfaces connect the air spaces mechanically or acoustically. Recompute net volumes and clearances whenever a part changes. Include pressure loading on the diaphragms and motion of the shell in the system response.

## Protection and instrumentation

Derive voltage, current, displacement and thermal limits from characterised hardware. Reserve peak headroom after EQ. Apply a subsonic high-pass suited to each alignment. Test limiter attack, recovery and audible gain changes on recorded signals before high-level playback. Inhibit high-power tests when any limit is unknown. Treat current sensing and nonlinear compensation as later experiments.

Reusable Python modules will own model inputs, geometry, radiation, DSP, optimization and measurement import. Store product configurations under designs and job adapters under infrastructure. Introduce each module with its first test.
