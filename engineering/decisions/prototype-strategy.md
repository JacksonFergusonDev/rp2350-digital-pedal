# Prototype Strategy

Status: **DECIDED 2026-11-24: skip the full breadboard prototype and go straight to a debug-friendly Rev A PCB.** A small codec-only prototype stays optional, for early firmware work.

## The question

The first plan was a full breadboard prototype (Pico 2 module, PCM3060 on an adapter, the whole analog front end, controls) before any PCB. That costs a few evenings of wiring and roughly $40 to $60 in parts. The question was whether that work buys enough risk reduction to justify it.

## Where the risk actually is

| Risk | Fix on a breadboard | Fix on a PCB without a prototype | Does a breadboard reduce it? |
|---|---|---|---|
| Analog values wrong (gain, headroom, filters) | Swap parts | Swap 0805 parts with an iron | Little: both are cheap fixes |
| Power, relays, USB-C | Rewire | Usually a bodge | No: standard datasheet circuits, and the breadboard wouldn't use the PCB's power design anyway |
| Chip-down RP2350A, flash, PSRAM | Not tested (the breadboard uses the Pico 2 module) | Respin | No |
| Codec wiring, straps and clocking | Move a jumper | Respin, unless the board is built to be changed | **Yes**, but the PCB can be designed to make this fixable |
| PIO I2S firmware | Software | Software | No: firmware bugs never need a new board |
| Enclosure fit | Not tested | Respin | No |

The codec section was the only real hardware risk a breadboard reduces, and two design choices make it fixable on the PCB instead:

- **PIO can use any GPIO.** A codec signal on the "wrong" RP2350 pin is fixed in firmware.
- **Codec straps sit on option resistors** (a fitted resistor for the decided level and a DNP footprint for the other), and the codec clock also goes to the RP2350. A wrong strap or clocking choice becomes a solder change or a firmware change. See [schematic options](codec.md#schematic-options-rev-a).

The datasheet itself is not the risk. Transcription mistakes are, and a pin-by-pin schematic review against the datasheet catches those.

## Decision

- **Rev A is a debug board as well as the product board:** test points on the audio path and power rails (the Test points sheet, added 2026-12-09), solder jumpers or option resistors where a choice might be wrong, 0805 passives in the analog and codec sections so they're easy to swap, and an SWD debug header.
- **Optional codec-only prototype** (Pico 2, PCM3060 on a TSSOP-28 adapter, the oscillator, two jacks, about $25): only if you want to develop the I2S firmware while Rev A is being laid out and fabricated. It is a schedule choice, not a risk reduction.
- **Plan time for a Rev B, but don't assume it.** If Rev A only needs value changes and cleanup, Rev A ships.

## What would trigger a Rev B

From most to least likely:

1. **Enclosure fit.** Jacks, pots, footswitches or the OLED don't line up with the Tayda holes, or a part hits the enclosure. Prevention: check the board in KiCad's 3D viewer against a 1590BB model, and hold a 1:1 printout against a real enclosure before ordering.
2. **Analog values from measurement.** These are value changes on the same footprints: an iron fix on Rev A and a BOM-only edit for Rev B. Not a reason for Rev B on their own.
3. **Wiring mistakes found in bring-up.** Each bodge wire becomes a proper trace.
4. **Noise from layout,** for example the USB boost converter coupling into the audio. This needs a layout change and can't be fixed with an iron.
5. **Cleanup.** Remove debug parts that turned out unnecessary. Optional.

Items 2 and 5 alone don't justify a respin. Items 1, 3 and 4 do when the board can't work in the enclosure or can't be fixed by hand. Ask PCBWay whether the sponsorship covers a revision before counting on one.
