# Analog Front End

> **Currency:** this project uses **CAD**. Prices below are marked **US$** where they came from USD sources; convert at roughly 1.4 CAD per USD.

Status: first-pass design, 2026-11-23, now captured in the [KiCad schematic](../hardware/kicad/README.md) (draft, not reviewed). Values are calculated, not measured. Codec facts used below come from the [codec decision](decisions/codec.md) (TI PCM3060 datasheet SLAS533B).

## Overview

```text
                 ┌──────────── relay (NC = bypass) ────────────┐
IN jack ─► protect/RF ─► U1A buffer ─► AA filter ─► PCM3060 ADC ─► RP2350 ─► PCM3060 DAC ─► U1B out stage ─► OUT jack
                                                       ▲ 12.288 MHz osc
9 V barrel ─┐
USB-C 5 V ─► boost ─┴─(diode-OR) ─► op-amp rail / LP2985 codec 5 V / 3.3 V LDO ─► RP2350   (details §1)
```

Two **TL072H**s (dual JFET op-amps, see the [op-amp decision](decisions/op-amp.md)): U1A input buffer, U1B left output stage, U5A right output stage, and U5B spare (or a Vbias buffer). **Mono in, stereo out.**

## Design targets

- **Input impedance ≈ 0.7–1 MΩ**, so guitar pickups aren't loaded (no tone loss).
- **Unity gain end to end** by default: 0 dBFS = 3 Vp-p at the input = 3 Vp-p at the output. That's enough headroom for hot humbuckers. Output volume/boost happens in firmware.
- Noise set by the codec, not the analog parts.
- **Power-off = bypass** (fail-safe true bypass).
- Cheap, common parts that PCBWay can source (sponsorship constraint).

## 1. Power: DECIDED, 9 V barrel + USB-C (either one runs the whole pedal)

> Updated 2026-11-25: the circuit is in the [power decision](decisions/power.md). A TPS563208 buck replaces the 3.3 V LDO (the larger OLED would make the LDO dissipate about 1.3 W), a TI TPS61085 replaces the MT3608, and the barrel input gains a PTC fuse and an SMAJ13A TVS. The table below is the first plan.

- **9 V barrel jack** (2.1 mm, center-negative): the pedalboard standard and main power input.
- **USB-C**: firmware updates, the preset editor, **and full power** (audio included) from a laptop, charger or power bank. One cable carries both data and power.
- The USB boost converter is **switched off whenever the barrel is plugged in**, so on a pedalboard no switching regulator runs at all.

```text
9 V barrel ─► D1 Schottky ──────────────────────┐
     └─► barrel-detect divider ─► U4 EN (off)   ├─(diode-OR)─► "9 V" rail ─┬─► 47 Ω/100 µF ─► op-amp rail + Vbias
USB-C VBUS ─► U4 boost 5→9 V ─► LC ─► D4 ───────┘                          ├─► U2 LP2985-5.0 ─► codec VCC (5 V analog)
                                                                           └─► U3 3.3 V LDO ─► RP2350 IOVDD/flash/PSRAM
                                                                                          └─► FB1 ─► codec VDD, OLED
USB-C D+/D− ─► 27 Ω ─► RP2350 USB_DP/USB_DM (native, per Raspberry Pi's minimal design)
USB-C CC1/CC2 ─► 5.1 kΩ to GND each (USB-C sources supply 5 V)
```

| Ref | Part | Purpose |
|---|---|---|
| J3 | 2.1 mm DC jack, center-negative (Tayda) | Standard pedal power |
| D1 | SS14 Schottky, series | Reverse-polarity protection, and one half of the diode-OR |
| D2 | SMBJ15A TVS (optional) | Clamps spikes and wrong adapters |
| J4 | USB-C receptacle (16-pin, USB 2.0) + 2 × 5.1 kΩ CC pulldowns + USB ESD diode array | Data + 5 V power |
| U4 | Boost converter, 5 → ~9 V, **≥1.5 A switch** (MT3608 or TI TPS61085, ~1.2 MHz) + 22 µH inductor + LC output filter | Same headroom on USB as on 9 V. The 9 V rail carries the whole ~200 mA load on USB power, so small 400 mA-switch parts (TPS61040 class) are too weak |
| Q/R | Divider (or small PFET) from barrel to U4 EN | **Boost off whenever 9 V is present** |
| D4 | SS14 Schottky | Other half of the diode-OR |
| R+C | 47 Ω + 100 µF | Filters the op-amp rail → **≈8.7 V** |
| R+R+C | 2 × 10 kΩ + 22 µF | **Vbias ≈ 4.35 V** for the op-amps |
| U2 | **LP2985-50** (SOT-23-5, Vin ≤ 16 V, ~30 µV noise) | **Codec VCC 5 V analog**, used for nothing else |
| U3 | 3.3 V LDO, Vin ≥ 12 V (AMS1117-3.3 class) | RP2350 IOVDD, QSPI flash, PSRAM, OLED, codec VDD (via FB1). The RP2350's internal switching regulator makes its own 1.1 V core supply from this (inductor per Raspberry Pi's minimal design) |
| FB1 | Ferrite bead + 10 µF + 0.1 µF | Keeps digital noise off the codec's VDD |

Cost of USB power over barrel-only: about **US$0.75–1.50** in parts (boost IC, inductor, diode, caps, enable divider), all PCBWay-placed.

Notes:

- **Ground loops:** a USB cable to a computer while the pedal feeds an amp can hum. That's fine at a desk. On stage, use 9 V (or a USB charger/power bank, not a computer).
- **USB power budget:** at most ~200 mA at 9 V ≈ **~350–400 mA from USB** at ~85% boost efficiency. That's within the 500 mA a USB 2.0 port or USB-C source provides by default. No USB-PD chip is needed.
- **Current budget at 9 V** (estimate): RP2350 + flash + PSRAM ~40–60 mA, OLED ~20 mA, 2 relays ~60 mA (only with the effect on), codec ~25 mA, op-amps ~5 mA, LEDs ~10 mA → **~200 mA max**. U3 drops 9 → 3.3 V at ~100 mA (≈0.6 W), so give it a SOT-223 with copper. A small buck could replace it later if heat is a problem.
- **Measure on the prototype:** noise floor on USB power vs 9 V.

## 2. Input stage

```text
IN tip ──┬── C1 47n ──┬── R2 1k ──┬──── U1A(+)      U1A: non-inverting, Rf = R5 10k (−in to out),
         │            │           │                      Rg = R6 (DNP = unity, 10k = 2×), Cf = 100p
        R1 2.2M      R3 1M     C2 220p
         │            │           │
        GND         Vbias        GND           (+ BAV99 clamp to rails at U1A(+) for ESD)

U1A out ── R7 470Ω ──┬── C4 4.7µF (+ toward op-amp) ── VINL (PCM3060 pin 25)
                     C3 4.7n C0G
                     │
                    AGND
```

| Part | Value | Why |
|---|---|---|
| R1 | 2.2 MΩ | Pulldown on the jack side. Keeps C1 discharged, so no pop when plugging in or switching |
| C1 | 47 nF C0G/film | Input coupling. With R3 → **3.4 Hz** high-pass |
| R3 | 1 MΩ to Vbias | Sets the DC operating point. **Input impedance ≈ R1‖R3 ≈ 690 kΩ** (raise R1 to 10 MΩ for ~0.9 MΩ) |
| R2 + C2 | 1 kΩ + 220 pF | RF filter (723 kHz). R2 also limits ESD current into the clamp diodes |
| R5/R6/C8/C9 | 10k / **DNP** / **DNP** 10 µF / 100 pF | Unity gain by default. Fit R6 = 10k and C8 = 10 µF for +6 dB with low-output single coils. R6 returns to ground through C8, so it doesn't load VBIAS |
| R7 + C3 | 470 Ω + 4.7 nF C0G | Anti-alias pole at **72 kHz** (the PCM3060 also has an internal 300 kHz filter and a 64× oversampling modulator). Loses only 0.4 dB into the 10 kΩ codec input |
| C4 | 4.7 µF aluminium electrolytic | Coupling into the codec (4.35 V op-amp side → 2.5 V codec side, so + toward the op-amp). The codec's 10 kΩ input gives a **3.4 Hz** high-pass, the value from TI's typical circuit. Electrolytic rather than X7R since 2026-12-09: ceramics in the audio path are microphonic and distort with DC bias (see the [GuitarPedalSTM32 review](decisions/guitarpedalstm32-review.md)) |
| VINR | 4.7 µF to AGND | Unused right channel, terminated |

**Headroom:** the codec clips at 3 Vp-p, so the op-amp's input swings from 2.85 V to 5.85 V around the 4.35 V bias. The TL072H accepts inputs from 1.5 V above ground up to the positive rail, so the buffer handles about 5.7 Vp-p before its input range runs out. The **codec clips first**, and that's detectable in firmware (clip LED / input meter).

### Op-amp choice: TL072H

The op-amps are TL072H, not the classic TL072: the classic part isn't specified on an 8.7 V single rail, and its input range doesn't reach down to 2.85 V above ground. See the [op-amp decision](decisions/op-amp.md) for the datasheet comparison and the noise correction.

## 3. Output stage

```text
VOUTL+ (pin 20) ── C5 10µF ── R8 10k ──┬── R19 750 ──┬── U1B(−)      U1B(+) ── Vbias
(VOUTL− pin 19: open)                  │             └── C6 470p ──┐
                                       ├── C18 3n3 ── GND           │
                                       └── R9 7.5k ─────────────────┴── U1B out ── R10 1k ── C7 10µF ──┬── to relay (effect out)
                                                                                                         R11 100k
                                                                                                         GND
```

| Part | Value | Why |
|---|---|---|
| C5 | 10 µF aluminium electrolytic, + toward R8 | DAC is centered at 2.5 V, op-amp at 4.35 V. The 10 kΩ input gives a 1.6 Hz high-pass. The 10 kΩ load meets the DAC's ≥5 kΩ AC-coupled spec |
| R8/R9 | 10k / 7.5k | **Gain −0.75**: DAC full scale 4 Vp-p → **3 Vp-p**, matching the input, so 0 dBFS in = 0 dBFS out = unity |
| R19, C18, C6 | 750 Ω / 3.3 nF C0G / 470 pF C0G | **2-pole multiple-feedback low-pass at 54 kHz** (Q about 0.71), TI's own example circuit (SLAS533B Figure 34c). Removes the DAC's out-of-band noise. See the [output filter decision](decisions/output-filter.md) |
| R10 | 1 kΩ | Keeps the op-amp stable when driving long cables. Short-circuit protection |
| C7 + R11 | 10 µF aluminium electrolytic (+ toward the op-amp) + 100 kΩ | Output coupling. R11 holds the jack side at 0 V, so the relay switches without a pop |

The inverting stage flips polarity. **Firmware negates the output samples** to compensate, which costs nothing. In exchange it saves parts compared with a divider + Sallen-Key filter.

The right channel's filter parts are R33 and C19.

**Stereo:** the right channel is an identical copy (VOUTR+ pin 18 → U5A, same values), with VOUTR− (pin 17) left open.

- Two mono jacks: **OUT L/MONO** and **OUT R**. OUT R uses a jack with a switch lug, so a GPIO sees whether a cable is plugged in. With only L plugged in, firmware sends a mono sum to L, so stereo effects don't lose half their sound on a mono rig.
- Cost of stereo vs mono: +1 TL072H, +1 relay and driver, +1 jack, ~10 passives, +1 GPIO, about US$2–3 total, and one more hole on the top panel. No real downside.

## 4. Bypass: relay true bypass

> Updated 2026-11-25: the circuit is in the [bypass decision](decisions/bypass.md). The relays are now Hongfa HFD27/009-S with 9 V coils on +9V, K1's second pole grounds the effect input in bypass, and OUT R detects a plug through a stereo jack's ring.

- **Two non-latching 5 V DPDT signal relays** (Hongfa HFD2/005-M or Panasonic TQ2-5V class), driven together, **NC contacts = bypass**.
  - K1 pole 1: OUT L ← NC: IN jack directly / NO: effect L.
  - K1 pole 2: effect input ← NO: IN jack / NC: input buffer grounded through R1 (in bypass the buffer is fully disconnected, so it doesn't load the guitar).
  - K2 pole 1: OUT R ← NC: IN jack (dry guitar on both outputs in bypass) / NO: effect R.
  - K2 pole 2: spare.
- **Unpowered = bypass**, so if the pedal loses power, the guitar signal still passes. The cost is ~60 mA (two coils) while the effect is on. A latching relay would save that but loses the fail-safe.
- Driven by an MMBT3904 NPN + 1N4148 flyback diode from a GPIO.
- **Pop-free switching:** two PhotoMOS switches (U11, U12) short the output jacks to ground while the relays change over, so the dry path and any DC step across the contacts are muted too, not just the DAC. Sequence: mute and fade the DAC, switch the relays after 10 ms, unmute at 20 ms, fade in. See the [output mute decision](decisions/output-mute.md).
- Footswitch: **soft-touch momentary SPST** (Tayda), read by a GPIO with firmware debounce. It doesn't carry audio, so it never clicks.

## 5. Controls (affects the earlier UI decision)

With the RP2350A placed directly on the board, all **4 ADC inputs** (GPIO26–29) are free. (On a Pico 2 module, GPIO29 is used to monitor the supply.)

- **4 pots** (B10K linear, Tayda) on GPIO26–29, each with 1 kΩ + 100 nF RC filtering, powered from 3.3 V. Raspberry Pi's minimal design ties ADC_AVDD straight to 3.3 V, and we follow it (see the [MCU decision](decisions/mcu.md)). Add a firmware moving average/hysteresis so values don't jitter.
- **LEDs:** effect-on LED plus a **clip LED** (red), each on a GPIO through a ~1–2 kΩ resistor. Firmware lights the clip LED (with a ~200 ms hold) whenever an input sample comes within ~0.5 dB of full scale.

## 6. Noise and level budget (calculated)

| Path | Full scale | Noise (20 Hz–20 kHz) | Dynamic range |
|---|---|---|---|
| Codec ADC alone (datasheet 99 dB) | 3 Vp-p (1.06 Vrms) | 11.9 µV | 99 dB |
| + TL072H (37 nV/√Hz at 1 kHz, 21 nV/√Hz at 10 kHz) + R2 + R7 | — | 12.5 µV | **98.6 dB** (op-amp costs 0.4 dB) |
| Output: DAC (103 dB SE) × 0.75 + TL072H (noise gain 1.75) + R8 + R9 | 3 Vp-p | 10.2 µV | **100.4 dB** |
| End to end (input chain + output stage) | 3 Vp-p | 16.1 µV | **96.4 dB** |

Op-amp noise is integrated from 20 Hz to 20 kHz with a 1/f fit to the two datasheet points (white noise 18.4 nV/√Hz, corner about 3 kHz). The classic 18 nV/√Hz assumption gave 96.9 dB end to end, so the correction costs 0.5 dB.

**Conclusion: the TL072H is good enough.** The codec's ADC still sets the input noise floor. A low-noise op-amp would mostly help the output stage, by about 2.5 dB there and well under 1 dB end to end, so it's only worth revisiting if Rev A measurements show audible hiss. A guitar at ~100–300 mVrms sits about 80–90 dB above the noise.

## 7. Layout rules for the PCB (later)

- **4-layer board** with a solid ground plane on layer 2 (see the [stackup decision](decisions/pcb-stackup.md)). Keep the codec's AGND pins and analog parts in an "analog island" with no digital traces crossing it. Digital return currents (RP2350, flash/PSRAM, OLED, relays) stay on their own side.
- Codec decoupling right at the pins: VCC, VDD, VCOM (0.1 µF + 10 µF each).
- 12.288 MHz oscillator next to the codec, with short SCKI traces and BCK/LRCK kept away from VINL/VOUTL.
- Input jack → buffer trace short. Keep the input and output traces far apart (feedback/oscillation risk at high gain).

## 8. Where parts come from

- **PCBWay (SMD, on the board):** TL072H (SOIC-8), LP2985-50, 3.3 V LDO, Schottkys, TVS, BAV99, MMBT3904, relay, all resistors/capacitors (C0G for audio-path caps under 10 nF, aluminium electrolytic for audio coupling, X7R for decoupling and bulk), ferrite, PCM3060, 12.288 MHz oscillator, **RP2354A (2 MB flash in package) + 8 MB PSRAM + 12 MHz crystal (ABM8-272-T3, the one Raspberry Pi qualified)**, USB-C connector, boost converter.
- **Tayda (panel, hand-soldered):** 1/4" jacks, DC jack, B10K pots, encoder, soft-touch footswitches, LED bezels, knobs.
- **Optional codec-only prototype:** see the [prototype strategy](decisions/prototype-strategy.md). The full breadboard prototype was dropped.

## Open items

- Confirm LCSC/PCBWay stock for the relay, LP2985-50 and the 12.288 MHz oscillator before schematic capture.
- Confirm PCBWay can source the RP2350A and PSRAM (BOM quote), or plan to consign them.
