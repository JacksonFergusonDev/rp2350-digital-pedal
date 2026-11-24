# Progress

The maintainer handoff: where things stand, what's open and what's next. Update it when those change or at a milestone, not for routine fixes. Git history records the rest.

[Engineering index](engineering/README.md) · [Direction](engineering/decisions/direction.md) · [Codec](engineering/decisions/codec.md) · [Analog front end](engineering/analog-front-end.md)

## State of the project

- Planning stage. Decided: our own C++ firmware on the Pico SDK, TI PCM3060 codec in hardware mode, mono in and stereo out, OLED + encoder + 4 pots, relay true bypass, 9 V barrel + USB-C power, Tayda 1590BB enclosure with drilling and UV printing, and an RP2350A with flash and PSRAM directly on the PCB, assembled by PCBWay. Licenses: GPL-3.0-or-later (code), CERN-OHL-S-2.0 (hardware), CC-BY-SA-4.0 (docs).
- The analog front end has a first-pass design with calculated values. Nothing has been built or measured yet.
- KiCad schematic started (branch `feat/schematic-codec-analog`): codec, audio input and audio output sheets are drafted and pass a netlist check against the design notes. See the [KiCad project](hardware/kicad/README.md).
- Plan: skip the breadboard and go straight to a debug-friendly Rev A PCB (option resistors on codec straps, test points, 0805 passives). A small codec-only prototype stays optional for early firmware work.

## Current

- Schematic capture in KiCad: review the three drafted sheets, then draw Power, MCU, Bypass and jacks, and Controls and UI.

## Unresolved

- TL072 input common-mode range: the TL072 is only specified to within about 4 V of its negative rail, and the buffer input swings down to about 2.85 V above ground at full scale. Check the datasheet and either raise VBIAS or switch to a part rated closer to the negative rail (for example the TL072H) before layout.
- Confirm PCBWay can source the RP2350A, PSRAM, relays, LP2985-50 and the 12.288 MHz oscillator, with a free BOM quote. Otherwise consign them.
- Email PCBWay with a timeline once parts sourcing and the full plan are underway.

## Next

- Firmware skeleton: PIO I2S slave with DMA, audio on core 1, passthrough at 48 kHz, then a noise-floor measurement on Rev A (or on the optional codec-only prototype).
- Finish the schematic, then lay out the PCB (panel part positions from the 1590BB and Tayda template, routing by hand), and generate the Tayda drill template from the layout.
- Export Gerbers, BOM and centroid, then get PCBWay and JLCPCB quotes for comparison.
