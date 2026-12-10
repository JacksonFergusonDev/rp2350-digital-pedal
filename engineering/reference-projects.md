# Reference Projects and Lessons Learned

Open-source pedal and audio projects worth studying, and the mistakes their authors made so we don't repeat them. Research done 2026-11-24 by a research agent that read each repository. The claims marked **checked** were verified against the primary source (datasheet, LICENSE file or commit) before being written here. Forum findings are paraphrased from the threads and are user reports, not measurements of ours.

## Projects to study

| Project | MCU / codec | What's published | License (from the LICENSE file) | Study it for |
|---|---|---|---|---|
| [torvalds/GuitarPedal](https://github.com/torvalds/GuitarPedal) | RP2354A chip-down / TI TAC5242 | KiCad for several board generations, firmware, WebMIDI editor, host test bench | **GPL-2.0 (checked). Read it, never copy it** | Closest build to ours: PIO I2S + DMA, audio on core 1 from RAM, 8 MB PSRAM board with CS1 on GPIO0, flash preset store, lessons in commit messages |
| [ploopyco/headphones](https://github.com/ploopyco/headphones) ("Gould") | RP2040 / **PCM3060** | Altium + PDF schematic with design notes, firmware | Hardware **CERN-OHL-S-2.0 (checked)**, firmware GPL-3.0-or-later | The only published RP2xxx + PCM3060 schematic. Unused codec pins, I2S guard grounds, ESD spark gaps. Its hardware license matches ours, so we may adapt it |
| [bkshepherd/DaisySeedProjects](https://github.com/bkshepherd/DaisySeedProjects) | Daisy Seed | KiCad 125B pedal (OLED, encoder, 6 pots, 2 footswitches, relay bypass, MIDI), multi-effect firmware with presets | **MIT (checked)**; its Dattorro module is GPL-3.0 | The most feature-similar pedal: relay + PhotoMOS mute sequence, knob dead zones, effect chains, MIDI preset recall |
| [GuitarML/GuitarPedalSTM32](https://github.com/GuitarML/GuitarPedalSTM32) | STM32H7B0 / CS4270 | KiCad, BOM, firmware, build notes | MIT; one LGPL-2.1 reverb file | Codec register readback, enclosure-fit build notes, int16 reverb buffers. Compared with our plan in the [review](decisions/guitarpedalstm32-review.md) |
| [WeebLabs/DSPi](https://github.com/WeebLabs/DSPi) | RP2040/RP2350 | Firmware with detailed specs | **GPL-3.0 (checked)** | PIO I2S **slave** input with a framing-slip watchdog, preset format with CRC, versioning and fade on load |
| [relic-se/zero-stomp](https://github.com/relic-se/zero-stomp) | RP2040/RP2350 / WM8960 | KiCad, CircuitPython | **GPL-3.0 (checked)** | A small pickup-mode knob implementation (`circuitpython/zero_stomp.py`, `Knob.value`). The author abandoned the board, see below |
| [relic-se/uChameleon_Hardware](https://github.com/relic-se/uChameleon_Hardware) | Pico 2 / TLV320AIC3204 | Hardware, CircuitPython | GPL-3.0 | zero-stomp's successor: analog mux for 6 pots, MIDI |
| [DavidMolTor/PicoFX](https://github.com/DavidMolTor/PicoFX) | Pico 2 / CS4272 | KiCad, Gerbers, BOM, no firmware | GPL-3.0 | Separate analog and digital LDOs behind ferrites |
| [profdc9/GuitarPico](https://github.com/profdc9/GuitarPico) | RP2040 / none (PWM DAC) | KiCad, firmware | No LICENSE file; headers say zlib | Effect chain of up to 16, flash presets, USB-serial text preset editor |
| [ShrapnelDSP](https://github.com/ShrapnelDSP/ShrapnelMonorepo) | ESP32 / **PCM3060** | Firmware | GPL-3.0-or-later | PCM3060 I2C driver, preset manager, parameter smoothing component |
| [electro-smith/libDaisy](https://github.com/electro-smith/libDaisy) and DaisySP | STM32H750 / PCM3060 (Seed Rev7), TAC5242 (Seed3) | Libraries | MIT | Default 48-sample block, PCM3060 driver, portable DSP library |
| [GuitarML/Funbox](https://github.com/GuitarML/Funbox), [GuitarML/Mercury](https://github.com/GuitarML/Mercury) | Daisy Seed | KiCad pedal, firmware, Neural Amp Modeler on an MCU | MIT, BSD-3-Clause | Effect programs. Its issues show what goes wrong when the BOM, schematic and PCB drift apart |
| [clevelandmusicco/HothouseExamples](https://github.com/clevelandmusicco/HothouseExamples) | Daisy Seed | Eagle hardware, many examples | Code GPL-3.0, hardware CC-BY-SA-4.0 | Footswitch edit and save modes |
| [mstratman/relay-bypass](https://github.com/mstratman/relay-bypass) | ATtiny | PCB, firmware | MIT | Soft-touch relay bypass with a 35 ms optocoupler mute |

Not yet inspected: Signal-Forge-DSP (a PCM3060 pedal on a 4-layer board), kwarc93/audio-multieffect (STM32 multi-effect), JonasNorling/guitarboard.

**Licenses we can't copy from:** torvalds/GuitarPedal (GPL-2.0-only), pedalpcb/terrarium and hamuro80/deepstomp (no license). CC-BY-SA-4.0 hardware (Hothouse, GuitarPico) isn't CERN-OHL-S, so learn from it without copying the files. Combining GPL-3.0-only code (DSPi, zero-stomp, PicoFX) makes our firmware effectively GPL-3.0-only, which is allowed.

## Lessons for our design

### Codec and analog

- **The PCM3060 needs a real low-pass filter after the DAC.** TI's datasheet says the built-in output filter "is not enough to attenuate the out-of-band noise" and recommends an external one (SLAS533B, DAC output section, **checked**). Daisy Seed Rev7 (the PCM3060 version) drew many noise complaints: users measured about 225 to 234 µVrms against 19 to 40 µVrms on earlier Seeds ([Daisy forum](https://community.daisy.audio/t/rev-7-noise-floor-vs-rev-4/4943)). A 3.3 kΩ + 2.2 nF RC at the codec output fixed it in a Terrarium ([PedalPCB forum](https://forum.pedalpcb.com/posts/305985)).
  - **Our output stage is TI's single-ended example with two parts missing.** Figure 34c of SLAS533B (**checked**) uses 10 kΩ in, 7.5 kΩ feedback and 470 pF, as ours does, plus 750 Ω and 3300 pF, which make it a 2-pole multiple-feedback low-pass at 54 kHz with the same gain of 0.75. Ours is only 1-pole at 45 kHz. Done: see the [output filter decision](decisions/output-filter.md).
- **The Daisy Rev7 runs its PCM3060 in hardware mode** (Electro-Smith staff on the forum). Its full schematic isn't public, so its strap settings are unknown.
- **The Daisy Seed3 moved to the TI TAC5242**, the codec Torvalds also uses, and builders report a lower noise floor than Rev7. That's an upgrade path if the PCM3060 disappoints on Rev A.

### Noise from the digital side

- **Block-rate tones.** Daisy pedals show a tone at the audio block rate (1 kHz for 48-sample blocks), present even in digital bypass and attributed to current-draw spikes at each block ([PedalPCB forum](https://forum.pedalpcb.com/goto/post?id=327114)). The same comparison rated a 4-layer SMD board the quietest and a through-hole board the noisiest. For us: keep the audio core's current draw steady (per-sample processing, as Torvalds and GuitarPico do, or small blocks), and use a solid ground plane, ideally on a 4-layer board.
- **OLED noise follows the screen content.** On the Daisy Patch, ripple on the OLED's 3.3 V feed coupled into the analog rail; a bulk capacitor or RC at the OLED fixed it ([Daisy forum](https://community.daisy.audio/t/audio-interference-from-oled/3420)). For us: give the OLED its own filtered 3.3 V (ferrite or RC plus bulk), keep its I2C away from the analog section, and limit refresh rate and contrast.
- **USB power.** Rev7 users found a weak USB supply made noise worse. Our USB-C boost path needs good filtering, and Rev A should be measured on USB power as well as on 9 V.
- **I2S signal integrity.** The Ploopy design grounds the pins next to the I2S lines and drives unused GPIOs low.

### Bypass

- **A firmware fade can't silence everything.** bkshepherd adds PhotoMOS switches (CPC1017N) that short the output to ground during the relay change. His sequence: mute, toggle the relay after 10 ms, unmute at 20 ms. mstratman's relay-bypass uses a 35 ms optocoupler mute. A fade can't cover the relay's dry path or a DC step across the contacts. Done: see the [output mute decision](decisions/output-mute.md).
- **Test the real fade path.** Torvalds' bypass crossfade ran backwards for months because the bench tests checked only the DSP function.

### RP2350 hardware and firmware

- **Crystal start-up hang.** About a quarter of cold boots on some of Torvalds' boards hung in `pll_init()`, before `main()` and the watchdog. The fix was raising `PICO_XOSC_STARTUP_DELAY_MULTIPLIER` to 64, the value many pico-sdk board files already use (commit 25424a3, **checked**). Set it in our board header from the start.
- **Flash writes block PSRAM.** During a flash erase or program, the QSPI interface is in direct mode, and XIP access from DMA, the debugger or the other core returns a bus fault (RP2350 datasheet §5.4.8.10, **checked**). PSRAM on CS1 sits behind the same interface, so saving a preset would crash core 1's delay-line access. Plan: fade the audio out around saves, or keep the delay line in SRAM during the save. Torvalds' 8 MB PSRAM board plans DMA between SRAM and PSRAM so core 1 never waits on QSPI. pico-sdk added a `hardware_psram` library in May 2026 that restores the CS1 settings after flash operations.
- **Flash write timing.** Torvalds measured a preset save at about 40 ms (erase 30 to 37 ms, program about 8.8 ms). Core 1 keeps playing only because all audio code runs from RAM (`__not_in_flash`), and a build script checks that.
- **GPIO leakage erratum E9.** RP2350 stepping A2 leaks current on inputs with the pad input enabled and pull-downs can latch. The datasheet's errata table (Appendix C.2, **checked**) lists it as fixed in A3, and Raspberry Pi's [A4 announcement](https://www.raspberrypi.com/news/rp2350-a4-rp2354-and-a-new-hacking-challenge/) lists it among the A4 fixes. Either way, production has moved to A4 and every RP2354 is A4 ([RP2354 decision](decisions/rp2354.md)). The design uses external pull-ups on the footswitch and encoder inputs regardless.
- **Core regulator inductor.** Keep copper pour out from under it (Torvalds added a rule area). He couldn't get the specified Abracon inductor at JLCPCB and substituted FTC201612S3R3MBCD.
- **BOOTSEL must be reachable in the box.** Torvalds found a BOOTSEL button "useless the moment the thing is screwed into a box". He wired BOOTSEL to the encoder's push switch through a Schottky diode, and added a MIDI command that reboots into BOOTSEL. Done: see the [BOOTSEL decision](decisions/bootsel-access.md).

### PIO I2S slave

- The widely copied `i2s_bidi_slave` program produced bit-shifted input until a fix (malacalypse PR #8).
- DSPi's slave program checks LRCK on both sides of every frame boundary and re-frames on a slip (`Documentation/Features/i2s_slave_input_spec.md`). Without that, one glitch on BCK can swap left and right or misalign the sign bit until reboot. Copy the idea (GPL-3.0).
- Torvalds starts the DMA before the state machines and enables the PIO state machines together (`pio_enable_sm_mask_in_sync`).

### Firmware architecture

- **Latency:** Torvalds and GuitarPico process one sample at a time. Daisy and bkshepherd use 48-sample blocks (1 ms).
- **Portable DSP:** Torvalds keeps the effects free of hardware code and runs the same files on a host test bench with shimmed hardware headers. That's a model for our portable-C++ rule.
- **Preset storage:**
  - Torvalds rotates presets through 4 kB slots, each with a sequence number and a SHA-256 check, so a torn write is never loaded.
  - DSPi uses CRC32, a data version with migration, and fades to silence on load.
  - bkshepherd autosaves a few seconds after the last change and recalls presets over MIDI with Bank Select plus Program Change.
- **USB:** Torvalds' effects describe their own parameters (ranges, units, help) so the web editor builds itself. He found heavy SysEx traffic disrupted USB audio until he queued messages.

### Knobs: pots or endless encoders

- **Pots with "jump on move"** (bkshepherd, GuitarPico): a knob takes over its parameter once it moves past a small tolerance, so values can jump after a preset recall. bkshepherd adds a 5 % dead zone at each end of travel and ignores knobs for 1 s after power-up.
- **Pots with pickup mode** (zero-stomp): after a preset load, a knob only takes over once it passes the stored value, and the OLED shows where the knob is.
- **Commercial pedals:** Strymon flashes LEDs until the knob matches the stored value. Darkglass and Eventide use encoders that show their position on LEDs.
- **Torvalds dropped his OLED and two-encoder menu**, saying editing seventeen effects that way "was never going to be pleasant". He moved deep editing to a WebMIDI app. One control per parameter beats menu-diving.
- **Mechanical:** zero-stomp's author abandoned the board partly over "physical design errors in the pcb" and called the OLED "a bad idea" (issue #1). Funbox builders were confused when the schematic, PCB and BOM drifted apart (issues #15, #20, #23). Keep the BOM generated from the schematic.

## Actions taken

All five were approved on 2026-11-24 and are in the schematic:

1. TI's 2-pole output filter on both output stages: [output filter](decisions/output-filter.md).
2. PhotoMOS output mute: [output mute](decisions/output-mute.md).
3. Filtered OLED supply: [OLED supply](decisions/oled-supply.md).
4. BOOTSEL on the encoder switch: [BOOTSEL access](decisions/bootsel-access.md).
5. 4-layer board: [PCB stackup](decisions/pcb-stackup.md).
6. Still open, for the firmware: the XOSC start-up delay, fade around preset saves (PSRAM), audio code in RAM, the I2S slip watchdog, and per-sample or small-block processing.
