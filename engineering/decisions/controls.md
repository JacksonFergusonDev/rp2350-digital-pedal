# Controls: Encoders and Panel Inputs

Status: **DECIDED 2026-11-25.** Six endless rotary encoders with push switches replace the 4 pots and single encoder in the [project direction](direction.md). All panel switches are read through a chain of three 74HC165 shift registers by a PIO state machine.

## What we need

- Enough controls to edit a complex effect (a delay with modulation, a reverb with filters) on one screen, without menu diving.
- Controls that never disagree with the stored sound when you change preset or page.
- Few RP2350 pins: the [pin map](mcu.md#gpio-pin-map) has about 15 free GPIOs once the codec, memory, relays, mute and USB are wired.

## Decision: 6 encoders with push

- **Endless encoders, not pots.** A pot has a physical position, so after a preset change it disagrees with the stored value and needs a pickup or jump mode (see [reference projects](../reference-projects.md)). An encoder has no position: it only reports steps, so the screen is always the truth.
- **A push switch on every knob.** Firmware uses it for reset to default, fine adjustment while held, a second layer of parameters, and selecting a parameter to fill the screen. Pots with momentary push switches are rare; on encoders it's standard.
- **Six, in one row under the OLED.** The screen shows 6 parameter columns in knob order. Six covers a complex effect on one page, or two effects in a chain with 3 knobs each, or 4 effect knobs plus 2 global ones (level, mix).
- **Part:** Alpha RE111F-41B3-15F-20P (Tayda A-6331): 11 mm, 20 detents, push switch, PCB mount, 6 mm D shaft. See the [panel parts](panel-parts.md) list.
- **Mounting tabs float.** The bushing already meets the enclosure through its nut, so grounding the tabs would add six more ground-to-chassis bonds. H1 stays the only one ([bypass decision](bypass.md)).

## Decision: read the switches through 74HC165 shift registers

Each encoder needs 3 inputs (A, B and push), so 6 encoders plus 3 footswitches need 21 inputs. Wired directly, that would take every free GPIO and leave none for the display.

- **Three 74HC165 parallel-in, serial-out registers in a chain** give 24 inputs on 3 GPIOs: `PANEL_LOAD_N` (GPIO8), `PANEL_CLK` (GPIO9) and `PANEL_DATA` (GPIO10).
- **A PIO state machine scans the chain continuously** and pushes each 24-bit snapshot to a FIFO, so the CPU decodes encoder steps from snapshots without bit-banging. Load and clock are consecutive pins so they can be PIO side-set pins.
- **Scan rate (calculated):** at a 4 MHz shift clock, 24 bits plus the load pulse take under 10 µs, so the chain can be scanned at tens of kHz. A 20-detent encoder spun fast (5 turns per second) gives about 400 quadrature transitions per second, so no step is missed.
- **Inputs:** 18 encoder lines, 3 footswitches, and 3 spares (pulled up, unused). The switch pulls its input to ground.
- **Filter on every input:** a 10 kΩ pull-up at the switch, then 10 kΩ in series and 10 nF to ground at the register, the filter Bourns suggests for its PEC11R encoders (Alpha publishes none). The time constants are 0.1 ms when the switch closes and 0.2 ms when it opens (calculated), far shorter than the 2.5 ms between steps of a fast-spun encoder. The 74HC165 has no Schmitt inputs, so a slow edge can read either way for one scan; the quadrature decoder ignores invalid transitions.
- **Read order:** U13 takes E1 A, E1 B, E1 push, E2 A, E2 B, E2 push, E3 A, E3 B on D0 to D7; U14 takes E3 push, E4 (A, B, push), E5 (A, B, push), E6 A; U15 takes E6 B, E6 push, FS1, FS2, FS3 and the 3 spares. After a load, the first bit out is U15 D7 and the last is U13 D0.
- **BOOTSEL:** encoder E1's push switch keeps the diode D9 to the BOOTSEL node, so holding E1 at power-up still enters BOOTSEL. Its net is `ENC1_SW`, with pull-up R57. See the [BOOTSEL decision](bootsel-access.md).

## Decision: an expression and aux jack on Rev A (2026-11-26)

A sixth jack on the back wall, J8, takes either an expression pedal or an external footswitch (single or dual). Adding it later would mean a new drilled enclosure, and it costs one jack and a few passives.

- **Part:** the same REAN NYS216 stereo jack as the audio jacks (Tayda A-7228), at x = 82 mm on the back wall, between DC and OUT R. See the [panel layout](../../hardware/panel/README.md).
- **Pins:** tip to `EXP_TIP` (GPIO26, ADC0) and ring to `EXP_RING` (GPIO27, ADC1). Sleeve is ground. GPIO28 and 29 stay on the expansion header, which also breaks out `EXP_TIP` and `EXP_RING` for probing.
- **Circuit (Controls sheet):** R73 (1 kΩ) feeds the ring from 3.3 V. Tip has a 100 kΩ pull-up (R76). Each line reaches its ADC pin through 1 kΩ (R74, R75) with 10 nF to ground (C91, C92) and a BAV99 clamp to the rails (D6, D11), because the jack is exposed to the outside world.
- **Expression pedal:** the standard TRS wiring, tip = wiper and ring = the pot's top end. Firmware reads both pins and uses the ratio, so the 1 kΩ feed and supply drift cancel, and calibrates heel and toe. With a 10 kΩ pedal the 100 kΩ pull-up bends the curve by under 3% (calculated). Pedals wired the other way round (ring = wiper) aren't supported.
- **Footswitch:** a switch shorts tip or ring (or both, for a dual switch) to the sleeve, which reads near 0 V. A TS plug grounds the ring permanently, drawing 3.3 mA through R73.
- The 3 spare 74HC165 inputs stay spare: the ADC pins already read footswitches.

## Freed pins

The pots' ADC pins (GPIO26 to 29) were freed by the encoders. GPIO26 and 27 now serve the expression jack, and GPIO28 and 29 go to the expansion header for supply monitoring or other uses later.

## Options considered

| Option | Verdict |
|---|---|
| **6 encoders with push, shift-register inputs** | **Chosen** |
| 4 encoders with push | Push-and-turn gives 8 slots, but complex effects would need paging |
| 4 pots and 1 encoder (the original plan) | Pots jump or need pickup mode after a preset change |
| Encoders on direct GPIOs | Only about 3 encoders fit the free pins |
| An I2C GPIO expander (MCP23017) | Works, but interrupts and I2C reads are slower and less regular than a PIO scan, and the display no longer uses I2C |

## Open items

- Check the Alpha drawing for the "-41" mounting style and bushing height before setting the PCB height.
