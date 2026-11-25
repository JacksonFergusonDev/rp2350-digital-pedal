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

## Decision: read the switches through 74HC165 shift registers

Each encoder needs 3 inputs (A, B and push), so 6 encoders plus 3 footswitches need 21 inputs. Wired directly, that would take every free GPIO and leave none for the display.

- **Three 74HC165 parallel-in, serial-out registers in a chain** give 24 inputs on 3 GPIOs: `PANEL_LOAD_N` (GPIO8), `PANEL_CLK` (GPIO9) and `PANEL_DATA` (GPIO10).
- **A PIO state machine scans the chain continuously** and pushes each 24-bit snapshot to a FIFO, so the CPU decodes encoder steps from snapshots without bit-banging. Load and clock are consecutive pins so they can be PIO side-set pins.
- **Scan rate (calculated):** at a 4 MHz shift clock, 24 bits plus the load pulse take under 10 µs, so the chain can be scanned at tens of kHz. A 20-detent encoder spun fast (5 turns per second) gives about 400 quadrature transitions per second, so no step is missed.
- **Inputs:** 18 encoder lines, 3 footswitches, and 3 spares reserved for an external footswitch jack. Each input has a pull-up to 3.3 V, and the switch pulls it to ground. Debounce RC values come with the Controls sheet, from the encoder's datasheet.
- **BOOTSEL:** encoder E1's push switch keeps the diode D9 to the BOOTSEL node, so holding E1 at power-up still enters BOOTSEL. Its net is `ENC1_SW`, with pull-up R57. See the [BOOTSEL decision](bootsel-access.md).

## Freed pins

The pots' ADC pins (GPIO26 to 29) go to the expansion header, ready for an expression pedal input or supply monitoring later.

## Options considered

| Option | Verdict |
|---|---|
| **6 encoders with push, shift-register inputs** | **Chosen** |
| 4 encoders with push | Push-and-turn gives 8 slots, but complex effects would need paging |
| 4 pots and 1 encoder (the original plan) | Pots jump or need pickup mode after a preset change |
| Encoders on direct GPIOs | Only about 3 encoders fit the free pins |
| An I2C GPIO expander (MCP23017) | Works, but interrupts and I2C reads are slower and less regular than a PIO scan, and the display no longer uses I2C |

## Open items

- Draw the Controls sheet: 74HC165 chain, pull-ups, debounce, encoder footprints, footswitch and LED connectors, OLED connector.
- Check the Alpha drawing for the "-41" mounting style and bushing height before setting the PCB height.
