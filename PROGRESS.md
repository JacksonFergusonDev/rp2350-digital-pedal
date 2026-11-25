# Progress

The maintainer handoff: where things stand, what's open and what's next. Update it when those change or at a milestone, not for routine fixes. Git history records the rest.

[Engineering index](engineering/README.md) · [Direction](engineering/decisions/direction.md) · [Codec](engineering/decisions/codec.md) · [Analog front end](engineering/analog-front-end.md)

## State of the project

- Planning stage. Decided: our own C++ firmware on the Pico SDK, TI PCM3060 codec in hardware mode, mono in and stereo out, a 3.12" 256×64 OLED, 6 encoders with push switches and 3 footswitches, relay true bypass, 9 V barrel + USB-C power, a Tayda 1590DD enclosure (landscape, top jacks) with drilling and UV printing, and an RP2350A with flash and PSRAM directly on the PCB, assembled by PCBWay. Licenses: GPL-3.0-or-later (code), CERN-OHL-S-2.0 (hardware), CC-BY-SA-4.0 (docs).
- The analog front end has a first-pass design with calculated values. Nothing has been built or measured yet.
- KiCad schematic in progress (branch `feat/schematic-codec-analog`): codec, audio input, audio output and MCU sheets are drafted and pass a netlist check against the design notes. The GPIO pin map is in the [MCU decision](engineering/decisions/mcu.md). See the [KiCad project](hardware/kicad/README.md).
- The [panel layout](hardware/panel/README.md) is a to-scale SVG generated from `hardware/panel/layout.toml`, with spacing and clearance checks.
- Plan: skip the breadboard and go straight to a debug-friendly Rev A PCB. See the [prototype strategy](engineering/decisions/prototype-strategy.md).

## Current

- Schematic capture in KiCad: four sheets drafted (codec, audio input, audio output, MCU), with the five changes from the [reference research](engineering/reference-projects.md#actions-taken). The pin map now has SPI for the OLED and a 74HC165 chain for the panel inputs ([controls decision](engineering/decisions/controls.md)). The Power sheet and the Bypass and jacks sheet are drafted ([power](engineering/decisions/power.md), [bypass](engineering/decisions/bypass.md)). Next: Controls and UI. Then review all sheets in the KiCad editor.

## Unresolved

- Buy 2 Tayda 3.12" OLEDs (A-8537, only 3 in stock on 2026-11-25), then confirm the pinout, mounting holes and active-area position. See the [display decision](engineering/decisions/display.md).
- Pick knobs, LED colours and bezels from the [panel parts shortlist](engineering/decisions/panel-parts.md).
- Confirm PCBWay can source the RP2350A, PSRAM, relays, LP2985-50, TL072H and the 12.288 MHz oscillator, with a free BOM quote. Otherwise consign them.
- Email PCBWay with a timeline once parts sourcing and the full plan are underway.

## Next

- Firmware skeleton: PIO I2S slave with DMA, audio on core 1, passthrough at 48 kHz, then a noise-floor measurement on Rev A (or on the optional codec-only prototype).
- Finish the schematic, then lay out the PCB (panel part positions from `hardware/panel/layout.toml` and the 1590DD Tayda template, routing by hand), and generate the Tayda drill template from the layout.
- Export Gerbers, BOM and centroid, then get PCBWay and JLCPCB quotes for comparison.
