# RP2350 Digital Pedal: Direction and Decisions

Status (2026-11-23): §1–4 decided as recommended. Open items are in the checklist at the bottom.

---

## 1. Write our own firmware or use existing firmware?

**What exists (all hobby or early-stage, none is a drop-in product firmware):**

| Project | MCU | Codec | Language | Notes |
|---|---|---|---|---|
| [PicoFX](https://github.com/DavidMolTor/PicoFX) | Pico 2 (RP2350) | CS4272 | C/C++ | Stereo guitar FX dev platform. Closest match to us. |
| [torvalds-GuitarPedal](https://hub.allspice.io/AllSpiceMirrors/torvalds-GuitarPedal) | RP2354A (bare chip) | TI codec | C | Effects on one core, separate web editor app. Good reference for architecture and KiCad layout. |
| [GuitarPico](https://github.com/profdc9/GuitarPico) | RP2040 | none (built-in ADC/PWM) | C | 16 chained effects, presets in flash. zlib / CC-BY-SA. Lower audio quality. |
| [zero-stomp](https://github.com/relic-se/zero-stomp) | RP2040/RP2350-Zero | WM8960 | CircuitPython | Programmable multi-FX. Python is too slow for serious DSP. |

**Recommendation: I write the firmware, using these projects as references** (codec driver, PIO I2S, effect algorithms).

- Any existing firmware locks us into its exact hardware (codec, pins, controls). Since we are designing a custom PCBA anyway, adapting someone else's firmware to our board is about as much work as writing a clean one.
- The hard, reusable parts are small and well understood: PIO I2S in/out with DMA, a codec init sequence, a block-based effect chain. The rest is effects and UI, which is the fun part and should be ours.
- **Alternative:** clone the PicoFX hardware (CS4272) so its code runs on day one. That's the fastest route to sound, but it inherits its design choices.

## 2. C++ or Rust?

**Recommendation: C++ on the official Pico SDK.**

| | C++ (Pico SDK) | Rust (embassy-rp / rp-hal) |
|---|---|---|
| PIO I2S | Official examples, pico-extras audio | `embassy-rp` has `PioI2sIn`/`PioI2sOut`; a [Rust CS4272 driver for rp235x](https://github.com/samuelleeuwenburg/cs4272) exists |
| DSP libraries | CMSIS-DSP (tuned for the Cortex-M33 FPU/DSP extensions) | Mostly hand-rolled; `micromath`, some crates |
| Wi-Fi (CYW43 on the "W") | Mature, lwIP, official | `cyw43` crate works, less battle-tested |
| Reference pedal code | Every project above is C/C++ | Essentially none for pedals |
| Safety, ergonomics | Manual care with buffers/ISRs | Great: borrow checker, async tasks for UI |
| Raspberry Pi support | First-class | Official support is [recent](https://www.raspberrypi.com/news/rust-on-rp2350/), community-led |

C++ has less friction for real-time audio, and every reference design is written in it. Rust is viable, and the better pick only if you want learning Rust to be part of this project. Either way, I'd use the RP2350's two cores like this: **core 1 = audio DSP only, core 0 = UI/controls/Wi-Fi.** The M33 has a single-precision FPU, so float DSP at 48 kHz is fine.

## 3. Single or multi-effect? Knob only or knob + screen?

**Recommendation: multi-effect, with a small OLED + rotary encoder + 3–4 pots.**

- **Knob/pots only:** works for 2–4 fixed effects with a selector switch. When you change effects, the pots map to new parameters and you can't see what they do. This gets painful past about 4 effects.
- **Encoder + screen:** you can see the effect name, parameter values, presets, and tuner. A 0.96"/1.3" 128×64 I2C OLED (SSD1306/SH1106) costs about $3 and is easy to drive.
- **Hybrid (recommended):** 3–4 pots for "live" parameters (shown on screen with their current function), plus 1 encoder w/ push for menus and effect selection. Footswitches: **bypass** + **preset/tap-tempo**.
- The Pico 2 **W** opens up a phone/browser editor over Wi-Fi as a stretch goal (see §6, it has a catch).

Suggested v1 effect set: clean boost/overdrive, delay (tap tempo), chorus/flanger, tremolo, reverb, tuner. Chain 2–3 at once.

## 4. Tayda drilling templates

**Yes, and it fits well.** Tayda's Box Tool (drill.taydakits.com, via the "Tayda Manufacturing Center" dashboard) handles both drilling and UV printing on one order. ([drill guide](https://www.taydaelectronics.com/enclosure-drill-service-guide), [UV printing](https://www.taydaelectronics.com/hardware/enclosures/enclosure-uv-printing-service.html))

- Coordinates in **mm only**. For powder-coated boxes, **add 0.4 mm to every hole diameter**. The guide also limits the number of holes per template, so check the current limit.
- UV artboards: **125B = 62 × 117 mm**, **1590BB = 90 × 115.5 mm**. Tolerance ±0.5 mm on the face.
- Forum posts say the tool has sometimes offered only the 125B. Check which enclosures it lists before we lay out the panel.
- I'll generate the hole list directly from the PCB layout (pots, encoder, LEDs, footswitches, jacks), so the drill template and PCB come from one source of truth.

**Watch out: the screen.** As far as I know, Tayda's service drills **round holes only**, so a rectangular OLED window isn't possible with it. I need to confirm this. Options:
1. Have Tayda drill the round holes, then cut the OLED window by hand (drill + file) using a printed guide.
2. Use a PCBWay CNC-machined aluminum enclosure, or have PCBWay CNC the window (may fall under the sponsorship).
3. Mount the display behind a 3D-printed or acrylic bezel.

**Enclosure size:** **1590BB** (119 × 94 mm) is my pick for 4 pots + encoder + screen + 2 footswitches. A 125B is possible with top-mounted jacks but tight.

## 5. Parts sourcing: PCBWay vs Tayda vs AliExpress vs local

### PCBWay sponsorship: what it means for the design
- It **mainly covers assembly** (plus fab and usually shipping). Components come from third-party suppliers, and **expensive parts may not be fully covered.** So: keep the BOM lean, avoid exotic or pricey parts, and prefer parts PCBWay can source easily.
- **Customs fees are on us.** Budget for import duties on the shipment.
- The flow: build a normal PCBA order, add it to the cart with the delivery address, send them the product number, and **stop before checkout**. They review it and decide what they'll cover.
- The **deliverable is GitHub + blog content** highlighting PCBWay. That's another reason for open hardware: KiCad files, BOM, build log and photos in this repo, with a README credit.
- The design was described to them as a Pico 2 W pedal. We're switching to the **plain Pico 2** (see §6.5) and will tell them in the timeline email.

| Source | What to get | Why |
|---|---|---|
| **PCBWay (PCBA)** | Bare PCB + **all SMD parts**: codec, op-amps, LDOs/buck, ESD, passives, crystal, relay (if used), **and the Pico 2** (castellated module, machine-placed). Optionally board-mounted through-hole parts PCBWay stocks (headers, DC jack) | Assembly labor is what the sponsorship covers, so push as much soldering onto them as possible, as long as the parts are cheap |
| **Tayda** | Enclosure + drill + UV print, 3PDT/soft-touch footswitches, Alpha pots, knobs, encoder, 1/4" jacks, DC jack, LED bezels, standoffs | Cheap pedal-specific parts. Their pots/jacks match the Box Tool's hole sizes |
| **AliExpress** | OLED modules, codec breakout boards for the prototype stage, spare knobs | Cheapest, but 2–4 week shipping and variable quality. Use it only for non-critical parts or where a dud is easy to replace |
| **Local (e.g. Micro Center)** | Genuine Pico 2 ×2–3, breadboard, jumpers, a few op-amps/caps for prototyping | Available now, so we can start prototyping today |

Rule of thumb: **anything on the PCB → PCBWay. Anything panel-mounted or mechanical → Tayda. Prototyping odds and ends → local/Ali.** I'll make panel parts through-hole, hand-soldered, and wired or board-mounted. That keeps assembly cheap and lets you swap parts later.

## 6. Other things we need to decide

1. **Audio codec**: the most important hardware choice. Candidates: **PCM3060** (24-bit, good SNR, used in Daisy-style designs), **CS4272** (PicoFX uses it, Rust driver exists), **WM8960/WM8731** (popular with a built-in input preamp, but check availability). I'll compare stock at PCBWay, noise specs, and package before we pick.
2. **Analog front end**: 1 MΩ input buffer (op-amp), anti-alias filter, output buffer/level. Run on 9 V with a split rail for headroom, or rail-to-rail on 5 V?
3. **Bypass**: true bypass (relay, so the soft-touch switch works with presets) vs buffered bypass. A relay lets the MCU control bypass and remember state.
4. **Power**: 9 V center-negative, reverse-polarity protection, current budget. Quiet regulation: LDO after a buck, and keep switching noise out of the audio path.
5. **Wi-Fi: DECIDED, no. Use the plain Pico 2.** What Wi-Fi would buy us: a phone/browser preset editor, over-the-air firmware updates, preset backup. But the aluminum enclosure blocks most of the signal, and a USB-C port covers firmware updates and a desktop editor without that problem. The plain **Pico 2** is cheaper, draws less current, and leaves GPIO23 under our control. GPIO23 sets the onboard SMPS to forced-PWM mode, which lowers supply ripple and helps the noise floor. (On the W, that pin goes through the radio chip.) The two boards share a footprint, so a Pico 2 W still fits if we ever change our minds. PCBWay will be told the design uses the non-W Pico 2.
6. **Mono or stereo** in/out.
7. **Extras**: expression pedal jack, MIDI (TRS), USB-C for firmware updates/editor, tuner.
8. **Sample rate / latency target**: proposed 48 kHz, 32–64 sample blocks (~1 ms).

## 7. Proposed phases

1. **Breadboard prototype**: Pico 2 + codec breakout + simple op-amp buffer. Get clean audio passthrough, then one effect. Proves the codec choice and the firmware skeleton.
2. **Firmware core**: effect chain, parameter system, OLED UI, presets in flash.
3. **Schematic + PCB (KiCad)** sized for the chosen enclosure. Generate the Tayda drill template from the same layout.
4. **PCBWay order** (PCBA) + **Tayda order** (enclosure, panel parts) in parallel.
5. **Assembly, tuning, more effects**, then stretch goals (Wi-Fi editor, MIDI).

---

## Decisions needed from you
- [x] Firmware: our own, borrowing from reference projects
- [x] Language: C++ on the Pico SDK
- [x] UI: encoder + OLED + 3 pots (Pico 2 has 3 ADC pins), 2 soft-touch footswitches
- [x] Bypass: non-latching relay, unpowered = bypass (see docs/ANALOG.md)
- [x] Analog front end: first pass in docs/ANALOG.md (TL072, unity gain)
- [x] Wi-Fi: none. Plain Pico 2 (non-W)
- [ ] Mono or stereo? (default for now: mono in, mono out, stereo-capable codec; see docs/CODEC.md)
- [x] Enclosure: 1590BB
- [x] Codec: TI PCM3060 (see docs/CODEC.md)
- [x] Share the PCBWay sponsorship details
- [ ] Email PCBWay with a timeline once parts sourcing and the full plan are underway
