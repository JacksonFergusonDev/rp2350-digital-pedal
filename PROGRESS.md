# Progress

The maintainer handoff: where things stand, what's open and what's next. Update it when those change or at a milestone, not for routine fixes. Git history records the rest.

[Engineering index](engineering/README.md) · [Direction](engineering/decisions/direction.md) · [KiCad project](hardware/kicad/README.md) · [Panel layout](hardware/panel/README.md) · [Analog front end](engineering/analog-front-end.md)

## Where we are

Goal for Rev A: order the PCB from PCBWay and the panel parts and enclosure from Tayda. As of 2026-11-26 the project is about 40% of the way there (a rough estimate). The schematic is drafted and the decisions are settled; PCB layout, the biggest remaining step, hasn't started.

| Area | Status |
|---|---|
| Design decisions | Settled: our own C++ firmware on the Pico SDK, PCM3060 codec, TL072H op-amps, RP2354A (2 MB flash in package) with PSRAM on the PCB, power, relay bypass, output mute, 4-layer stackup, a 1590DD enclosure with all jacks on the back, 6 encoders with push, 3 footswitches, a 3.12" SSD1322 OLED, an expression jack, and one main board. See the [engineering index](engineering/README.md) |
| Schematic | All 9 sheets drafted (241 parts plus 27 test pads), ERC clean and netlist-checked against the design notes. Updated 2026-12-09 from the [GuitarPedalSTM32 review](engineering/decisions/guitarpedalstm32-review.md). Next: your review in the KiCad editor |
| Panel layout | To-scale [drawing](hardware/panel/README.md) with automated fit checks. Dimensions marked "verify" are still estimates |
| Footprints and mechanical stack | Not started. Most parts use KiCad's standard footprints; the NYS216 jack, the encoder and the connectors need checking or drawing |
| PCB layout and routing | Not started |
| Manufacturing files, quotes, Tayda drill template | Not started |
| Firmware | Not started. It doesn't block ordering |

Nothing has been built or measured. Every performance number in the docs is calculated or from a datasheet.

## Plan to ordering

Who does what: Claude draws, checks and routes; you review in KiCad and make the calls marked as yours.

1. ~~**Controls and UI sheet.**~~ Done 2026-11-26. The 74HC165 chain with pull-ups and debounce, 6 encoders, footswitch and LED connectors, the OLED connector, and the expression jack J8 ([controls](engineering/decisions/controls.md)). GPIO26 and 27 now go to J8.
2. **Email PCBWay** (current) with the full BOM and a rough timeline. Ask for a sourcing check and a free BOM quote, so parts they can't get (RP2354A, or the RP2350A plus external flash as the fallback; PSRAM, HFD27 relays, TL072H, PCM3060, the 12.288 MHz oscillator) turn up before layout, not after. Their answer runs in parallel with steps 3 to 5.
3. **Schematic review** (current, in parallel). You look over every sheet in the KiCad editor; Claude does a pin-by-pin check against the datasheets.
4. **Footprints.** Assign every footprint and draw the missing ones from the manufacturers' drawings: REAN NYS216, Alpha RE111F (confirm the "-41" mounting style), the connectors.
5. **Mechanical stack.** Set the board outline and its height inside the 1590DD so the encoder bushings, LED legs and jack centres line up, with a keep-out for the lid-mounted OLED ([panel parts](engineering/decisions/panel-parts.md#mounting-pcb-mount-most-panel-parts-recommended)). Check it in KiCad's 3D view. If the encoder and jack heights can't both work on one board, split into two. Pick up the mechanical items in the [review's deferred list](engineering/decisions/guitarpedalstm32-review.md#deferred-pick-up-at-the-step-named).
6. **PCB layout.** Claude places the panel parts from `hardware/panel/layout.toml`, then the RP2350, power, codec and analog circuits following each datasheet's layout guidance, and does a first routing pass, with tented vias and no exposed copper under panel parts (see the review's layout items). Then we review together in KiCad: you look, Claude fixes. The USB pair gets recalculated for PCBWay's stackup first.
7. **Checks and outputs.** Design-rule check, a final review, then Gerbers, BOM and placement files. Check every polarised part's rotation in PCBWay's placement preview, L1 first, and settle the review's part swaps (CPC1018N, R3). Get the PCBWay quote, plus a JLCPCB quote for comparison that stays private.
8. **Tayda drill and UV template**, generated from the same layout so the holes match the board.
9. **Order.** PCB from PCBWay; one Tayda order with the drilled, printed enclosure and every panel part. Meanwhile, start the firmware skeleton.

## Unresolved

- **Deferred review findings.** The [GuitarPedalSTM32 review](engineering/decisions/guitarpedalstm32-review.md#deferred-pick-up-at-the-step-named) lists layout, mechanical, part-swap, bring-up and firmware items, each tagged with the plan step where it's due. Recommendation: work through each group when its step starts, and tick items off in that record.
- **One Tayda order or two** (your call). Proposed: one order at step 9, to save about $25 in extra shipping. That works because every PCB-mounted panel part has a manufacturer's drawing, and the OLED, the one part without a drawing, now mounts to the lid instead of the PCB. The risk is stock: Tayda had only 3 OLEDs on 2026-11-26. If they sell out first, the fallback is the Newhaven NHD-3.12-25664UC (about US$42 to 46 at DigiKey), which keeps the same window and firmware. See the [display decision](engineering/decisions/display.md#sourcing).
- **Spares in that order:** 2 OLEDs if still in stock, one spare each of the encoder, NYS216 jack and footswitch (about US$4.30 together, less than a second shipment), and a few knob styles, LED colours and bezels to choose from while building. Knobs must fit a 6 mm D shaft and be under about 24 mm across; avoid blue and white LEDs.
- Pick the boost and buck inductors and the input fuse from parts PCBWay stocks, and check the SMAJ13A clamp against Littelfuse's datasheet ([power](engineering/decisions/power.md)).
- Check LCSC stock for the TL072H and the HFD27 relays again before the BOM goes to PCBWay.

## Only answerable on Rev A hardware

The noise floor against the 96.4 dB calculation (on barrel and on USB power), whether screen content shows up as audio noise, relay click and mute timing, OLED current and buck temperature, BOOTSEL entry by holding E1 at power-up, and the output filter's response. Each is listed in its decision record.

## Firmware, after ordering

PIO I2S slave with DMA, audio on core 1, passthrough at 48 kHz; the PIO panel scanner; the SSD1322 driver; then a noise-floor measurement on Rev A. See the [prototype strategy](engineering/decisions/prototype-strategy.md).
