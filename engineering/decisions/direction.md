# RP2350 Digital Pedal: Direction and Decisions

> **Currency:** this project uses **CAD**. Prices below are marked **US$** where they came from USD sources; convert at roughly 1.4 CAD per USD.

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

> Superseded 2026-11-25: six encoders with push switches, three footswitches and a 3.12" OLED. See the [controls](controls.md), [footswitches](footswitches.md) and [display](display.md) decisions.

- **Knob/pots only:** works for 2–4 fixed effects with a selector switch. When you change effects, the pots map to new parameters and you can't see what they do. This gets painful past about 4 effects.
- **Encoder + screen:** you can see the effect name, parameter values, presets, and tuner. A 0.96"/1.3" 128×64 I2C OLED (SSD1306/SH1106) costs about US$3 and is easy to drive.
- **Hybrid (recommended):** 3–4 pots for "live" parameters (shown on screen with their current function), plus 1 encoder w/ push for menus and effect selection. Footswitches: **bypass** + **preset/tap-tempo**.
- The Pico 2 **W** opens up a phone/browser editor over Wi-Fi as a stretch goal (see §6, it has a catch).

Suggested v1 effect set: clean boost/overdrive, delay (tap tempo), chorus/flanger, tremolo, reverb, tuner. Chain 2–3 at once.

## 4. Tayda drilling templates

**Yes, and it fits well.** Tayda's Box Tool (drill.taydakits.com, via the "Tayda Manufacturing Center" dashboard) handles both drilling and UV printing on one order. ([drill guide](https://www.taydaelectronics.com/enclosure-drill-service-guide), [UV printing](https://www.taydaelectronics.com/hardware/enclosures/enclosure-uv-printing-service.html))

- Coordinates in **mm only**. For powder-coated boxes, **add 0.4 mm to every hole diameter**. The guide also limits the number of holes per template, so check the current limit.
- UV artboards: **125B = 62 × 117 mm**, **1590BB = 90 × 115.5 mm**. Tolerance ±0.5 mm on the face.
- Forum posts say the tool has sometimes offered only the 125B. Check which enclosures it lists before we lay out the panel.
- I'll generate the hole list directly from the PCB layout (pots, encoder, LEDs, footswitches, jacks), so the drill template and PCB come from one source of truth.

**The screen window: solved.** Tayda's Box Tool supports rectangles and triangles as well as round holes, so Tayda cuts the OLED window as a rectangle, with no hand work.

**Enclosure size:** **1590BB** (119 × 94 mm) is my pick for 4 pots + encoder + screen + 2 footswitches. A 125B is possible with top-mounted jacks but tight.

> Superseded 2026-11-25: a 1590DD, landscape, with top jacks. See the [enclosure decision](enclosure.md).

## 5. Parts sourcing: PCBWay vs Tayda vs AliExpress vs local

### PCBWay sponsorship: what it means for the design

- It **mainly covers assembly** (plus fab and usually shipping). Components come from third-party suppliers, and **expensive parts may not be fully covered.** So: keep the BOM lean, avoid exotic or pricey parts, and prefer parts PCBWay can source easily.
- **Customs fees are on us.** Budget for import duties on the shipment.
- The flow: build a normal PCBA order, add it to the cart with the delivery address, send them the product number, and **stop before checkout**. They review it and decide what they'll cover.
- The **deliverable is GitHub + blog content** highlighting PCBWay. That's another reason for open hardware: KiCad files, BOM, build log and photos in this repo, with a README credit.
- The design was described to them as a Pico 2 W pedal. The final board uses the **RP2350 chip directly** (§8), with no Pico module and no Wi-Fi. Tell them in the timeline email.

| Source | What to get | Why |
|---|---|---|
| **PCBWay (PCBA)** | Bare PCB + **all SMD parts**: codec, op-amps, LDOs/buck, ESD, passives, crystal, relays, **and the RP2350A + flash + PSRAM + crystal** (see §8). Optionally board-mounted through-hole parts PCBWay stocks (headers, DC jack) | Assembly labor is what the sponsorship covers, so push as much soldering onto them as possible, as long as the parts are cheap |
| **Tayda** | Enclosure + drill + UV print, 3PDT/soft-touch footswitches, Alpha pots, knobs, encoder, 1/4" jacks, DC jack, LED bezels, standoffs | Cheap pedal-specific parts. Their pots/jacks match the Box Tool's hole sizes |
| **AliExpress** | OLED modules, codec breakout boards for the prototype stage, spare knobs | Cheapest, but 2–4 week shipping and variable quality. Use it only for non-critical parts or where a dud is easy to replace |
| **Local electronics store** | Genuine Pico 2 ×2–3 (prototype only), breadboard, jumpers, a few op-amps/caps for prototyping | Available now, so we can start prototyping today |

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

## 8. Final PCB: RP2350A chip-down. DECIDED

**Decision:** put the **bare RP2350A chip directly on the final PCB** with 16 MB flash + 8 MB PSRAM, with PCBWay sourcing and placing it. The firmware carries over unchanged because it's the same chip. (Updated 2026-11-24: the full breadboard step was dropped; see the [prototype strategy](prototype-strategy.md).)

| | Pico 2 module on the PCB | RP2350A chip-down |
|---|---|---|
| Parts cost | ~US$5 module | ~US$1.10 chip + ~US$1.50 (16 MB flash, 12 MHz crystal, inductor, caps) |
| Extra RAM | None possible (the module's QSPI bus isn't exposed) | **8 MB PSRAM** (APS6404L-class, ~US$1) on QSPI CS1 → **~87 s** of mono delay/looper memory instead of ~4 s |
| ADC pins for pots | 3 | **4** (GPIO26–29, since there's no VSYS sense) |
| USB-C | Pads under the module's test points (needs checking) | Wired straight to the chip |
| Noise | Good | Slightly better: full control of the ground plane and supplies (the RP2350 still has its own internal switching core regulator) |
| Risk | Very low | First board might not boot. Mitigated by copying Raspberry Pi's official minimal KiCad design |
| Hand prototyping | Breadboard-friendly | QFN-60, needs reflow, so PCBWay does it (sponsored assembly) |

How to check PCBWay can supply it: their turnkey assembly sources parts from distributors (RP2350A is stocked at LCSC and DigiKey, ~US$1.10–1.70). Upload a BOM to the **PCBWay assembly quote** (pcbway.com/quotesmt.aspx). It's free, needs no payment, and comes back with a price for each line or flags anything they can't get. We can also simply ask PCBWay before ordering. The fallback is consigning the chips (buying them ourselves and sending them in).

**Evaluated: Waveshare RP2350-USB-C module** (PCBWay gift shop, US$5.49). It's an RP2350A on a small castellated board with 2 MB flash, **no PSRAM**, **15 GPIO**, an RT9013 3.3 V LDO and 2 USB-C ports: the main one is the RP2350's native USB (programming/power), and the second is a "PIO-USB" port, a software USB host for plugging in USB devices like a MIDI controller. The male/female wording comes from its two variants: RP2350-USB-C has a female PIO-USB port, RP2350-USB-CM a male plug. **Not a fit:** no PSRAM, and 15 GPIO is fewer than we need (~20). Chip-down stays the plan. Its [schematic](https://github.com/waveshareteam/RP2350-USB-C/blob/main/hardware/schematics/RP2350-USB-C.pdf) is a handy second reference for an RP2350 + USB-C layout.

References: [Hardware design with RP2350](https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008280-DS-2-hardware-design-with-rp2350.pdf) (includes minimal KiCad designs), [RP2350 on general sale](https://www.raspberrypi.com/news/rp2350-now-available-to-buy-a-high-performance-secure-microcontroller-for-your-next-project/), [LCSC RP2350A](https://www.lcsc.com/product-detail/C42411118.html), [PCBWay assembly FAQ](https://pcbway.com/assembly-faq.html).

---

## Decisions needed from you

- [x] Firmware: our own, borrowing from reference projects
- [x] Language: C++ on the Pico SDK
- [x] UI: encoder + OLED + 4 pots (chip-down RP2350A frees the 4th ADC input), 2 soft-touch footswitches. Superseded by 6 encoders, 3 footswitches and a 3.12" OLED ([controls](controls.md))
- [x] Bypass: non-latching relay, unpowered = bypass (see [analog front end](../analog-front-end.md#4-bypass-relay-true-bypass))
- [x] Analog front end: first pass in [analog front end](../analog-front-end.md) (TL072H, unity gain)
- [x] Wi-Fi: none. Plain Pico 2 (non-W) for prototyping
- [x] Mono in, **stereo out** (2 output jacks, sums to mono when only L is plugged in)
- [x] Clip LED (firmware-driven). Superseded: clipping shows on the OLED, and the 3 LEDs sit above the footswitches ([footswitches](footswitches.md))
- [x] OLED window: Tayda rectangle cutout
- [x] Power: 9 V barrel + USB-C (data + full power; boost off when barrel present), see [analog front end §1](../analog-front-end.md#1-power-decided-9-v-barrel--usb-c-either-one-runs-the-whole-pedal)
- [x] Enclosure: 1590BB. Superseded by the 1590DD ([enclosure](enclosure.md))
- [x] Codec: TI PCM3060 (see [codec decision](codec.md))
- [x] Share the PCBWay sponsorship details
- [x] Final PCB: RP2350A chip-down + 16 MB flash + 8 MB PSRAM (§8). The full breadboard prototype was later dropped for a debug-friendly Rev A (see [prototype strategy](prototype-strategy.md)); a Pico 2 module is only for the optional codec-only prototype
- [x] Licenses: GPL-3.0-or-later for code, CERN-OHL-S-2.0 for hardware, CC-BY-SA-4.0 for docs (copyleft on both, so derivatives stay open)
- [ ] Email PCBWay with a timeline once parts sourcing and the full plan are underway
