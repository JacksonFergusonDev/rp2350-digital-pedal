# Footswitches

Status: **DECIDED 2026-11-25.** Three soft-touch momentary footswitches, about 55 mm apart, each with an LED above it.

## What we need

- Bypass, plus quick access to the things you change mid-song (tap tempo, presets), without bending down to the knobs.
- Spacing a foot can hit reliably while playing.
- Silent switching: the switches only signal the RP2350, and the [relays](../analog-front-end.md) switch the audio.

## Decision

- **Three footswitches** at 55 mm centres in the [1590DD](enclosure.md), the spacing used on commercial 3-switch pedals. The [panel layout](../../hardware/panel/README.md) checks at least 25 mm from each footswitch to the nearest knob edge (32 mm as drawn).
- **Default functions:** left is bypass, middle is tap tempo, right is preset (tap for next, hold for previous). Firmware can remap them per preset.
- **Part:** PIC PBS24B4 soft-touch SPST momentary (Tayda A-1091). Soft touch means no click.
- **Inputs:** read through the [74HC165 chain](controls.md) with the encoders, so they cost no extra GPIOs.
- **LEDs:** one 3 mm LED above each footswitch (`LED_1` to `LED_3`, GPIO11, 12 and 19, PWM for dimming). The separate clip LED is dropped: the OLED shows clipping instead.
- **External footswitch:** the [expression and aux jack](controls.md#decision-an-expression-and-aux-jack-on-rev-a-2026-11-26) J8 takes a single or dual footswitch, read on two ADC pins.

## Options considered

| Option | Verdict |
|---|---|
| 2 footswitches | Bypass plus one function; fits a 1590XX but leaves no room for tap and preset together |
| **3 footswitches** | **Chosen** |
| 4 footswitches | Would need about 45 mm spacing in a 1590DD, too tight for a foot |

## Open items

- Confirm the PBS24B4 bushing diameter, nut size and body depth from the delivered part.
