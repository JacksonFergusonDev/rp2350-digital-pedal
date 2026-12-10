# Review Against GuitarML's GuitarPedalSTM32

Status: **REVIEWED 2026-12-09.** Four findings changed the Rev A schematic and plan. The rest are tracked below with the step where each gets picked up, so nothing is lost before it's due.

## What this is

[GuitarML/GuitarPedalSTM32](https://github.com/GuitarML/GuitarPedalSTM32) is an open pedal with an STM32H7B0, a Cirrus CS4270 codec on I2C, a 5 V single-rail MCP6002 and OPA1652 analog stage, one relay plus a CPC1018N output mute, 6 pots, 2 toggles, 2 footswitches and an expression input. It's a 4-layer board assembled by JLCPCB. A review agent read its README, KiCad files, BOM and firmware on 2026-12-09 and compared them with our plan. Their repository publishes no measurements, so nothing below is a measured number of theirs.

**License:** MIT (`LICENSE.txt`), which is compatible with our GPL-3.0-or-later. Two exceptions: `software/util/reverbsc_int16.{h,cpp}` is LGPL-2.1 (Electrosmith, Costello and others; usable in GPL-3.0 code through LGPL-2.1 §3, keeping the notices) and `Delays/delayline_reverse.h` is MIT (Adam Fulford). Keep the copyright notices and cite the source if you adapt any of it.

## Acted on (2026-12-09)

| Finding | What changed | Where |
|---|---|---|
| Our [prototype strategy](prototype-strategy.md) promised test points, but the schematic had none | New **Test points** sheet: 27 pads (TP1 to TP27) on every supply rail, 4 through-hole GND pads, CODEC_SCKI, the I2S lines, CODEC_RST_N, OUT_MUTE, RELAY_DRV, the codec analog input and outputs, FX_IN and FX_OUT_L/R. Bare pads, so they're out of the BOM | [KiCad README](../../hardware/kicad/README.md) |
| They read back every codec register at start-up. Ours runs in hardware mode, so nothing confirms the codec is alive until audio flows | **DNP I2C links** R77 (DEMP/SDA to GPIO28) and R78 (FMT/SCL to GPIO29), the RP2350's I2C0 pins, already spare on J6 | [Codec decision](codec.md#i2c-control-option) |
| Their README calls class-2 MLCCs in the audio path a cost compromise. Ours (C4, C5, C7, C10, C12) were X7R ceramics, which turn knocks on the enclosure into signal (piezo effect) and distort a little with DC bias across them | **Polarised aluminium electrolytics** (Panasonic EEE-FK series, 4 × 5.8 mm SMD), + toward the op-amp side | [Analog front end](../analog-front-end.md) |
| Their README warns that KiCad's placement rotations didn't match the assembler's for most ICs, relays, transistors, LDOs and diodes | **Placement-preview check** added to step 7 of the plan, with L1 (polarity-marked inductor) first | [PROGRESS.md](../../PROGRESS.md) |

## Deferred: pick up at the step named

### Layout (steps 5 and 6)

- **No exposed copper under panel parts.** Their pots shorted to the back of the board without dust covers, and toggle bases needed tape. Tent all vias, and add copper keep-outs on the top layer under the encoder bodies, the jacks and the lid-mounted OLED.
- **Spread the GND test pads** near the codec, the power section and the MCU, so a scope ground clip is always close.
- **Keep the I2C link stubs short:** place R77 and R78 next to the codec, with GPIO28 and 29 running to J6 and the codec as one route.

### Mechanical and build (steps 5, 8 and assembly)

- **Solder the panel parts with the board fitted** in the drilled enclosure, using the enclosure as the height guide (their build order). The BOM already marks the encoders, jacks and LEDs as hand-soldered. Write this into the build guide when `docs/` gets one.
- **Back-wall hole clearance:** consider about 0.5 mm extra on the jack holes, since the board fixes the jacks in a second plane. Tayda's drilling tolerance is about ±0.5 mm (see the [direction record](direction.md)). Decide when the Tayda template is generated.

### Part swaps (before the BOM is final, step 7)

- **CPC1018N instead of the CPC1017N** for the output mute (same 4-pin SOP, LCSC C133069 per their BOM). The review agent recalled about 0.8 Ω on-resistance against 16 Ω, which would deepen the calculated mute from about 36 dB to about 62 dB against R10. **Not yet checked:** confirm the on-resistance, LED drive current and switching time in the IXYS datasheet before swapping. See the [output mute decision](output-mute.md).
- **Input impedance:** R3 at 2.2 MΩ instead of 1 MΩ raises the input from about 690 kΩ to about 1.1 MΩ (calculated, R1 ∥ R3), closer to their 1 MΩ. A value change only. Check it doesn't upset the input bias or noise figures in the [analog front end](../analog-front-end.md).

### Rev A bring-up

- **Level matching:** their firmware scales the effect path by an empirical 1.2 to match the bypass level. Our unity gain is calculated only, so measure effect level against bypass on Rev A and keep a firmware trim constant.
- **Hot or active pickups:** document a −6 dB input option. Raising R7 from 470 Ω to about 10 kΩ divides against the codec's 10 kΩ input, and C3 would drop to keep the anti-alias pole near 72 kHz (about 440 pF with R7 ∥ 10 kΩ, calculated; check against the codec's input impedance tolerance). Footprint value swaps only.
- **Electrolytic leakage:** the new output coupling caps leak a little DC into R11. Listen for a click when the relay switches, and lower R11 if there is one.
- **Codec I2C check:** if the I2C links are fitted, read the codec's registers back at start-up and print the result on UART0.

### Firmware (when firmware starts)

- **Reverb in SRAM, not PSRAM.** Their ReverbSc buffer is 98,936 int16 samples, about 198 KB (calculated), and fits the RP2350's 520 KB SRAM. Reverb reads and writes scattered addresses every sample, which suits QSPI PSRAM behind the XIP cache badly. Keep reverb in SRAM, possibly as int16, and use PSRAM for long delays and the looper with block DMA. The [RP2354 decision](rp2354.md) lists reverb among PSRAM uses; revise that when the memory map is written.
- **Use a hardware timer for the mute sequence.** Their debounce and mute timers count 0.25 ms audio callbacks while the comments say milliseconds.
- **Pass parameters through a lock-free queue** from core 0 to core 1, and smooth every parameter, not just delay time. Their "lock" is only a flag.
- **"Last control moved wins"** between a knob and the expression pedal: their handover pattern is a good fit for our encoders plus expression.
- **Report codec start-up failures** on UART0 or the LEDs. Their init returns error codes nothing reads.

## Confirmations (no change)

- **Relay topology:** grounding the effect input in bypass and switching the output between dry and return matches our K1. Their coil runs from the shared 5 V audio rail; ours runs from +9V, which keeps relay current off the audio supply.
- **Mute timing:** they mute and switch the relay at the same instant, then unmute about 10 ms later. Our mute, wait, switch, wait, unmute sequence covers the PhotoMOS switching time.
- **Headroom:** their 5 V single rail limits headroom. Our TL072H on about 8.7 V is the better choice.
- **Protection:** they have no input RF or ESD protection and no supply TVS or fuse. Ours are justified.
- **Boot straps:** their BOOT0 floats, so boards boot into the bootloader until option bytes are set. Our boot straps are defined in hardware.
- **Debug access:** they have JTAG only. Our USB-C, BOOTSEL and UART on J6 are worth keeping.
- **Codec sourcing:** they chose the discontinued CS4270 for price. The PCM3060 is active.
- **Small DMA blocks:** their 12-frame double buffer (a callback every 0.25 ms, about 0.5 ms of buffering, calculated) supports our plan for small blocks on core 1.
- **Expression jack:** they drive the ring from an op-amp. Our 1 kΩ feed with BAV99 clamps tolerates a TS plug shorting the ring.
- **One board:** they use one board with single-sided assembly, as we do, and note that commercial pedals put controls on a separate board on a ribbon cable, the fallback our [panel parts](panel-parts.md) record keeps.

## Not applicable

STM32 specifics (non-cacheable buffers through the MPU, the SAI as clock master from the PLL, option bytes, the CubeIDE `main.cpp` workaround), JLCPCB's extended-part fee, and pots and toggles where we have encoders.
