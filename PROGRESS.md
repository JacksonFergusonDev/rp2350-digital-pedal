# Progress

The maintainer handoff: where things stand, what's open and what's next. Update it when those change or at a milestone, not for routine fixes. Git history records the rest.

[Engineering index](engineering/README.md) · [Direction](engineering/decisions/direction.md) · [Codec](engineering/decisions/codec.md) · [Analog front end](engineering/analog-front-end.md)

## State of the project

- Planning stage. Decided: our own C++ firmware on the Pico SDK, TI PCM3060 codec in hardware mode, mono in and stereo out, OLED + encoder + 4 pots, relay true bypass, 9 V barrel + USB-C power, Tayda 1590BB enclosure with drilling and UV printing, and an RP2350A with flash and PSRAM directly on the PCB, assembled by PCBWay. Licenses: GPL-3.0-or-later (code), CERN-OHL-S-2.0 (hardware), CC-BY-SA-4.0 (docs).
- The analog front end has a first-pass design with calculated values. Nothing has been built or measured yet.

## Current

- Writing the breadboard prototype shopping list, grouped by vendor (local store, Tayda, DigiKey or Mouser), with prices in CAD.

## Unresolved

- Confirm PCBWay can source the RP2350A, PSRAM, relays, LP2985-50 and the 12.288 MHz oscillator, with a free BOM quote. Otherwise consign them.
- Email PCBWay with a timeline once parts sourcing and the full plan are underway.

## Next

- Order the breadboard prototype parts.
- Firmware skeleton: PIO I2S slave with DMA, audio on core 1, passthrough at 48 kHz, then a noise-floor measurement.
- After the prototype passes audio: measure, adjust the analog front end, then draw the schematic and PCB in KiCad and generate the Tayda drill template from the layout.
