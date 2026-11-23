# Analog Front End

Status: first-pass design, 2026-11-23. Values get confirmed on the breadboard before schematic capture in KiCad.
Codec facts used below come from [CODEC.md](CODEC.md) (TI PCM3060 datasheet SLAS533B).

## Overview

```
                 ┌──────────── relay (NC = bypass) ────────────┐
IN jack ─► protect/RF ─► U1A buffer ─► AA filter ─► PCM3060 ADC ─► RP2350 ─► PCM3060 DAC ─► U1B out stage ─► OUT jack
                                                       ▲ 12.288 MHz osc
9 V ─► reverse-pol. ─┬─► RC filter ─► op-amp rail (≈8.7 V) + Vbias (≈4.35 V)
                     ├─► LP2985-5.0 (low-noise LDO) ─► codec VCC 5 V (analog)
                     └─► AMS1117-5.0 ─► Schottky ─► Pico 2 VSYS ─► Pico 3V3 ─► ferrite ─► codec VDD, OLED
```

One **TL072** (dual JFET op-amp) handles the whole audio path: half A is the input buffer, half B the output stage.

## Design targets
- **Input impedance ≈ 0.7–1 MΩ**, so guitar pickups aren't loaded (no tone loss).
- **Unity gain end to end** by default: 0 dBFS = 3 Vp-p at the input = 3 Vp-p at the output. That's enough headroom for hot humbuckers. Output volume/boost happens in firmware.
- Noise set by the codec, not the analog parts.
- **Power-off = bypass** (fail-safe true bypass).
- Cheap, common parts that PCBWay can source (sponsorship constraint).

## 1. Power

| Ref | Part | Purpose |
|---|---|---|
| J3 | 2.1 mm DC jack, center-negative (Tayda) | Standard pedal power |
| D1 | SS14 / 1N5817 Schottky, series | Reverse-polarity protection (~0.3 V drop) |
| D2 | SMBJ15A TVS (optional) | Clamps spikes and wrong adapters (18 V etc.) |
| C | 100 µF electrolytic + 0.1 µF | Bulk input |
| R+C | 47 Ω + 100 µF | Filters the op-amp rail → **≈8.7 V** |
| R+R+C | 2 × 10 kΩ + 22 µF | **Vbias ≈ 4.35 V** for the op-amps |
| U2 | **LP2985-50** (SOT-23-5, Vin ≤ 16 V, ~30 µV noise) | **Codec VCC 5 V analog**, used for nothing else |
| U3 | AMS1117-5.0 (SOT-223) | 5 V digital → Pico 2 VSYS |
| D3 | Schottky (SS14) U3 → VSYS | Lets USB and 9 V both be connected safely. The Raspberry Pi Pico datasheet recommends this |
| FB1 | Ferrite bead + 10 µF + 0.1 µF | Pico 3V3_OUT → **codec VDD 3.3 V** and OLED |

- Separate analog and digital 5 V regulators keep Pico and OLED switching currents off the codec's analog supply.
- **Current budget** (estimate): Pico 2 ~30–50 mA, OLED ~20 mA, relay ~30 mA, codec ~25 mA, op-amp ~3 mA, LEDs ~5 mA → **~150 mA**. U3 dissipates ~0.4 W, which is fine for a SOT-223 with copper. Any standard 9 V pedal supply works.
- In firmware, drive **GPIO23 high** to put the Pico 2's buck converter into PWM mode (less ripple).

## 2. Input stage

```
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
| R5/R6/Cf | 10k / **DNP** / 100 pF | Unity gain by default. Populate R6 = 10k for +6 dB with low-output single coils |
| R7 + C3 | 470 Ω + 4.7 nF C0G | Anti-alias pole at **72 kHz** (the PCM3060 also has an internal 300 kHz filter and a 64× oversampling modulator). Loses only 0.4 dB into the 10 kΩ codec input |
| C4 | 4.7 µF | Coupling into the codec (4.35 V op-amp side → 2.5 V codec side). The codec's 10 kΩ input gives a **3.4 Hz** high-pass, the value from TI's typical circuit |
| VINR | 4.7 µF to AGND | Unused right channel, terminated |

**Headroom:** the codec clips at 3 Vp-p. The TL072 can swing about 5.7 Vp-p on an 8.7 V rail, so the **codec clips first**, and that's detectable in firmware (clip LED / input meter). The op-amp's input stays ±1.5 V around 4.35 V, far from the TL072's phase-reversal region near the negative rail.

## 3. Output stage

```
VOUTL+ (pin 20) ── C5 10µF ── R8 10k ──┬── U1B(−)      U1B(+) ── Vbias
(VOUTL− pin 19: open)                  ├── R9 7.5k ──┐
                                       └── C6 470p ──┴── U1B out ── R10 1k ── C7 10µF ──┬── to relay (effect out)
                                                                                         R11 100k
                                                                                         GND
```

| Part | Value | Why |
|---|---|---|
| C5 | 10 µF | DAC is centered at 2.5 V, op-amp at 4.35 V. The 10 kΩ input gives a 1.6 Hz high-pass. The 10 kΩ load meets the DAC's ≥5 kΩ AC-coupled spec |
| R8/R9 | 10k / 7.5k | **Gain −0.75**: DAC full scale 4 Vp-p → **3 Vp-p**, matching the input, so 0 dBFS in = 0 dBFS out = unity |
| C6 | 470 pF C0G | Reconstruction low-pass at **45 kHz**, which removes the DAC's out-of-band noise |
| R10 | 1 kΩ | Keeps the op-amp stable when driving long cables. Short-circuit protection |
| C7 + R11 | 10 µF + 100 kΩ | Output coupling. R11 holds the jack side at 0 V, so the relay switches without a pop |

The inverting stage flips polarity. **Firmware negates the output samples** to compensate, which costs nothing. In exchange it saves parts compared with a divider + Sallen-Key filter.

## 4. Bypass: relay true bypass

- **Non-latching 5 V DPDT signal relay** (Hongfa HFD2/005-M or Panasonic TQ2-5V class), **NC contacts = bypass**.
  - Pole 1: OUT jack ← NC: IN jack directly / NO: effect output (R10/C7).
  - Pole 2: effect input ← NO: IN jack / NC: input buffer grounded through R1.
- **Unpowered = bypass**, so if the pedal loses power, the guitar signal still passes. The cost is ~30 mA while the effect is on. A latching relay would save that but loses the fail-safe.
- Driven by an MMBT3904 NPN + 1N4148 flyback diode from a GPIO.
- **Pop-free switching in firmware:** footswitch press → fade DAC output to zero (~5 ms) → toggle relay → wait ~5 ms → fade in. A purely analog pedal can't do this.
- Footswitch: **soft-touch momentary SPST** (Tayda), read by a GPIO with firmware debounce. It doesn't carry audio, so it never clicks.

## 5. Controls (affects the earlier UI decision)
The Pico 2 brings out only **3 ADC inputs** (GP26–28; the 4th ADC channel monitors VSYS on the board). So:
- **3 pots** (B10K linear, Tayda) on GP26–28, each with 1 kΩ + 100 nF RC filtering, powered from the Pico's filtered `ADC_VREF`. Add a firmware moving average/hysteresis so values don't jitter.
- A **4th pot** would need a 74HC4051 mux or an I2C ADC. I recommend sticking with **3 pots + encoder + OLED**.

## 6. Noise and level budget (calculated)

| Path | Full scale | Noise (20 Hz–20 kHz) | Dynamic range |
|---|---|---|---|
| Codec ADC alone (datasheet 99 dB) | 3 Vp-p (1.06 Vrms) | 11.9 µV | 99 dB |
| + TL072 (18 nV/√Hz) + 1 kΩ | — | 12.2 µV | **98.8 dB** (op-amp costs 0.2 dB) |
| Output: DAC (103 dB SE) × 0.75 + TL072 + resistors | 3 Vp-p | 9.0 µV | **101.4 dB** |

**Conclusion: the TL072 is good enough.** A $2–3 boutique op-amp (OPA1642) would change the result by less than 0.2 dB, because the codec sets the noise floor. A guitar at ~100–300 mVrms sits about 80–90 dB above the noise.

## 7. Layout rules for the PCB (later)
- One solid ground plane. Keep the codec's AGND pins and analog parts in an "analog island" with no digital traces crossing it. Digital return currents (Pico, OLED, relay) stay on their own side.
- Codec decoupling right at the pins: VCC, VDD, VCOM (0.1 µF + 10 µF each).
- 12.288 MHz oscillator next to the codec, with short SCKI traces and BCK/LRCK kept away from VINL/VOUTL.
- Input jack → buffer trace short. Keep the input and output traces far apart (feedback/oscillation risk at high gain).

## 8. Where parts come from
- **PCBWay (SMD, on the board):** TL072 (SOIC-8), LP2985-50, AMS1117-5.0, Schottkys, TVS, BAV99, MMBT3904, relay, all resistors/capacitors (C0G for audio-path caps under 10 nF, X7R/electrolytic for coupling/bulk), ferrite, PCM3060, oscillator, Pico 2 (castellated).
- **Tayda (panel, hand-soldered):** 1/4" jacks, DC jack, B10K pots, encoder, soft-touch footswitches, LED bezels, knobs.
- **Breadboard prototype:** through-hole equivalents (TL072 DIP, film caps, 78L05 instead of the SMD regulators), mostly from Tayda. See the parts list in CODEC.md.

## Open items
- Confirm LCSC/PCBWay stock for the relay, LP2985-50 and the 12.288 MHz oscillator before schematic capture.
- Decide whether to add a clip LED driven by firmware (free, just a GPIO).
- Stereo output: still mono. Adding a TRS output later means one more TL072 half (a second TL072) plus a jack.
