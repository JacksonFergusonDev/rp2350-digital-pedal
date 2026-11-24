# OLED Supply Filtering

Status: **DECIDED 2026-11-24.** The OLED module gets its own filtered 3.3 V rail, `+3V3_OLED`.

## What we need

An OLED draws current in bursts that follow what's on screen, as rows switch and its internal charge pump runs. That ripple must not reach the 3.3 V rail that the RP2350, the codec's digital supply and the ADC reference share.

## Evidence

On the Daisy Patch, audio noise followed the OLED's displayed content. The cause was ripple on the OLED's 3.3 V supply coupling into the analog rail, and a large bulk capacitor or an RC filter at the OLED fixed it. Lowering contrast helped a little. Sources are in the [reference projects](../reference-projects.md#noise-from-the-digital-side).

## Decision

- **FB2** (BLM18PG221SN1D ferrite, 220 Ω at 100 MHz) from `+3V3` to `+3V3_OLED`, with **C59 22 µF** and **C61 100 nF** at the OLED side. Shown on the MCU sheet. The OLED connector on the Controls sheet uses `+3V3_OLED`.
- A ferrite rather than a resistor: the OLED draws roughly 20 mA, and a resistive RC would drop enough voltage to starve modules that have their own regulator.
- The I2C pull-ups stay on `+3V3`.
- Firmware: limit the refresh rate and contrast, and avoid redrawing the whole screen when nothing changed.
- Layout: keep the OLED connector and its I2C traces on the digital side, away from the codec and the op-amps.

## Open items

- Measure audio noise on Rev A with the screen blank, static and animating.
