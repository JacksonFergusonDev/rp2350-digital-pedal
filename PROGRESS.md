# Progress

The maintainer handoff: where things stand, what's open and what's next. Update it when those change or at a milestone, not for routine fixes. Git history records the rest.

[Engineering index](engineering/README.md) · [Direction](engineering/decisions/direction.md) · [Codec](engineering/decisions/codec.md) · [Analog front end](engineering/analog-front-end.md)

## State of the project

- Planning stage. Decided: our own C++ firmware on the Pico SDK, TI PCM3060 codec in hardware mode, mono in and stereo out, OLED + encoder + 4 pots, relay true bypass, 9 V barrel + USB-C power, Tayda 1590BB enclosure with drilling and UV printing, and an RP2350A with flash and PSRAM directly on the PCB, assembled by PCBWay. Licenses: GPL-3.0-or-later (code), CERN-OHL-S-2.0 (hardware), CC-BY-SA-4.0 (docs).
- The analog front end has a first-pass design with calculated values. Nothing has been built or measured yet.
- KiCad schematic in progress (branch `feat/schematic-codec-analog`): codec, audio input, audio output and MCU sheets are drafted and pass a netlist check against the design notes. The GPIO pin map is in the [MCU decision](engineering/decisions/mcu.md). See the [KiCad project](hardware/kicad/README.md).
- Plan: skip the breadboard and go straight to a debug-friendly Rev A PCB. See the [prototype strategy](engineering/decisions/prototype-strategy.md).

## Current

- Schematic capture in KiCad: four sheets drafted (codec, audio input, audio output, MCU). Next: Power, then Bypass and jacks, then Controls and UI. Then review all sheets in the KiCad editor.

## Unresolved

- Decide the design changes proposed by the [reference research](engineering/reference-projects.md#proposed-actions): 2-pole output filter, PhotoMOS output mute, filtered OLED supply, BOOTSEL on the encoder switch, 4-layer board.
- Pick the panel parts from the [shortlist](engineering/decisions/panel-parts.md): OLED, LED colours, bezels, pot shaft and knobs. The Bypass and jacks and Controls and UI sheets wait for this.
- Confirm PCBWay can source the RP2350A, PSRAM, relays, LP2985-50, TL072H and the 12.288 MHz oscillator, with a free BOM quote. Otherwise consign them.
- Email PCBWay with a timeline once parts sourcing and the full plan are underway.

## Next

- Firmware skeleton: PIO I2S slave with DMA, audio on core 1, passthrough at 48 kHz, then a noise-floor measurement on Rev A (or on the optional codec-only prototype).
- Finish the schematic, then lay out the PCB (panel part positions from the 1590BB and Tayda template, routing by hand), and generate the Tayda drill template from the layout.
- Export Gerbers, BOM and centroid, then get PCBWay and JLCPCB quotes for comparison.
