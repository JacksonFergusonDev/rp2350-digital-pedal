# Audio Codec Selection

> **Currency:** this project uses **CAD**. Prices below are marked **US$** where they came from USD sources; convert at roughly 1.4 CAD per USD.

Status: **DECIDED 2026-11-23: TI PCM3060** (PCM3060PWR, TSSOP-28). Rev A will confirm it (see the [prototype strategy](prototype-strategy.md)).

## What we need

- Stereo-capable 24-bit ADC + DAC at 48 kHz. The pedal is mono for now, so the second channel is spare.
- **ADC noise matters most.** The guitar signal is small, so the input converter sets the noise floor.
- Active production and stock at LCSC-type suppliers, so PCBWay can source it cheaply (sponsorship constraint).
- A package PCBWay can place that we can still hand-solder for the prototype. TSSOP beats QFN here.
- Simple control: few or no registers to configure.

## Candidates

| | **TI PCM3060** | **Cirrus CS4272K** | **Cirrus WM8960** | **Everest ES8388** | **Cirrus WM8731** |
|---|---|---|---|---|---|
| ADC dynamic range | 99 dB | 114 dB | ~94 dB SNR (A-wt) | ~95 dB* | n/a |
| DAC dynamic range | 104 dB | 114 dB | ~98 dB* | ~96 dB* | n/a |
| Status | Active | CS4272-CZZ **obsolete**. CS4272K is the recommended replacement and is in production | Active | Active | **EOL** (last delivery Dec 2023) |
| Approx. price (qty 1) | ~US$3–5 (LCSC C2651841) | ~US$4–12, varies a lot | ~US$2–4* | ~US$1* | — |
| Package | TSSOP-28 | TSSOP-28 | QFN-32 | QFN-28 | — |
| Control | **Hardware pins (no I2C needed)** or I2C/SPI | Standalone pins or I2C/SPI | I2C only, many registers | I2C, many registers | — |
| Analog supply | 5 V (more headroom) | 5 V analog, 3.3 V digital | 3.3 V | 3.3 V | — |
| Analog I/O | Single-ended in, differential **or single-ended** out | Differential in and out | Single-ended, headphone-oriented | Single-ended | — |
| Pedal precedent | **Daisy Seed Rev7** (replaced the EOL WM8731) | **PicoFX** (Pico 2) + Rust driver | zero-stomp, ESP32 pedal projects | Cheap dev boards | Old Daisy Seed, many hobby builds |

\* From memory, not verified this session. Check the datasheet before relying on these.

Sources: [PCM3060 datasheet](https://www.ti.com/lit/gpn/PCM3060), [CS4272 product page](https://cirrus.com/products/cs4272), [CS4272-CZZ obsolete at DigiKey](https://www.digikey.com/en/products/detail/cirrus-logic-inc/CS4272-CZZ/923162), [CS4272K-CZZ](https://www.digikey.com/en/products/detail/cirrus-logic-inc/CS4272K-CZZ/16529581), [WM8960 datasheet](https://cdn.sparkfun.com/assets/a/3/a/7/4/WM8960_datasheet_v4.2.pdf), [Cirrus EOL list](https://cirrus.com/products/eol), [LCSC PCM3060PWR](https://www.lcsc.com/product-detail/C2651841.html), [LCSC CS4272-CZZR](https://www.lcsc.com/product-image/C2151111.html), [Daisy Seed PCM3060 thread](https://forum.electro-smith.com/t/advice-needed-on-adding-external-codec/4518), [PicoFX](https://github.com/DavidMolTor/PicoFX), [Rust CS4272 driver](https://github.com/samuelleeuwenburg/cs4272).

## Ruled out

- **WM8731**: end-of-life, and Cirrus advises against it for new designs. Its THD+N is also widely reported as weak for guitar.
- **WM8960 / ES8388**: cheap, but these are consumer chips built for headphones and microphones, with lower ADC performance and long register setup. The WM8960 is still handy as a quick breakout-board sanity test, but not for the final board.

## Recommendation: **TI PCM3060**, with CS4272K as the upgrade path

Why PCM3060:

1. **Active part, cheap, and stocked** at LCSC, so it's friendly to the sponsorship (they may not fully cover pricey parts).
2. **Proven for exactly this job.** Electro-Smith moved the Daisy Seed to it when the WM8731 went EOL, and a lot of guitar pedals now run on it.
3. **Hardware control mode**: a few strap pins configure it, with no I2C driver needed for audio to flow. Less firmware to debug at bring-up.
4. **5 V analog supply** gives more input swing and headroom than the 3.3 V consumer codecs.
5. **TSSOP-28**: PCBWay can place it, and we can hand-solder it onto a US$1 adapter board for the breadboard prototype.
6. 99 dB ADC dynamic range is roughly where a guitar rig's own noise (pickups, cable, amp) takes over.

Trade-offs:

- ~~Differential DAC output needs a diff-to-SE op-amp stage.~~ **Not needed.** Hardware mode has a single-ended output option, and per the datasheet it gives up only ~1 dB (dynamic range: 103 dB single-ended vs 104 dB differential).
- The **ADC input impedance is only 10 kΩ**, so the guitar must go through a high-impedance buffer first (we planned one anyway).
- The CS4272K is about 15 dB quieter on paper. It stays the fallback if the prototype noise floor disappoints. Its pinout differs, so that decision has to happen before PCB layout.

## Confirmed configuration (from the TI datasheet, SLAS533B)

Hardware ("H/W") control mode, so **no I2C/SPI driver is needed** to get audio running:

| Pin | Name in H/W mode | Strap | Result |
|---|---|---|---|
| 28 | MODE | **220 kΩ ±5% pull-up to VDD** | H/W mode, **single-ended** outputs (220 kΩ pull-down = differential; tied directly to DGND/VDD = I2C/SPI) |
| 27 | IFMD | **HIGH** | **ADC is master at 256 fs** (generates BCK1/LRCK1); DAC is slave. LOW = both slave |
| 1 | FMT | **LOW** | 24-bit I2S for ADC and DAC (HIGH = 24-bit left-justified) |
| 2 | DEMP | **LOW** | De-emphasis off |
| 15 | RST | RP2350 GPIO (or RC) | Active-low reset/power-down. MODE is sampled at reset |

Electrical facts that drive the schematic:

- **Supplies:** VCC (pin 24) = **5 V analog**, VDD (pin 7) = **3.3 V digital**. Digital inputs are 5 V tolerant and outputs swing to ~3.3 V, so they connect **directly to the RP2350** with no level shifting.
- **ADC input:** full scale = 0.6 × VCC = **3 Vp-p** at 5 V, biased at VCC/2 internally, **10 kΩ input impedance**. TI's typical circuit AC-couples it with 4.7 µF (≈3 Hz high-pass).
- **DAC output (single-ended):** full scale = 0.8 × VCC = **4 Vp-p**, centered at VCC/2. Needs AC coupling and a load ≥5 kΩ (AC-coupled). Use VOUTL+/VOUTR+ and leave the "–" pins **open**.
- **VCOM (pin 21):** decouple with 0.1 µF + 10 µF. It's a high-impedance reference (≈12.5 kΩ, ±1 µA), so don't use it to bias the op-amps.
- **Performance @ 48 kHz (typ):** ADC SNR/DR 99 dB, THD+N –93 dB. DAC DR 103 dB single-ended / 104–105 dB differential, THD+N –94 dB.
- **Separate clock pins:** ADC uses SCKI1/BCK1/LRCK1, DAC uses SCKI2/BCK2/LRCK2. System clock ratios: 256/384/512/768 fs for the ADC.

## Schematic options (Rev A)

The [schematic](../../hardware/kicad/README.md) makes the risky choices changeable on the bench, so a wrong guess costs a soldering iron rather than a board respin:

- **Strap pins on option resistors.** MODE, IFMD, FMT and DEMP each have a fitted resistor for the decided level and a DNP footprint for the other level.
- **RST pulled low (R28, 10 kΩ).** The codec stays in reset until firmware has started and releases it, which avoids a power-on pop.
- **33 Ω series resistors** at the drivers of BCK, LRCK, DOUT and the 12.288 MHz clock, to damp ringing on the clock lines.
- **CODEC_SCKI also goes to the RP2350.** If the ADC-master scheme below ever fails, firmware can lock to the codec clock (clock input pin) and drive BCK/LRCK itself with IFMD strapped low.
- **I2C control option** (R77, R78, DNP since 2026-12-09). See below.

### I2C control option

Hardware mode gives no sign the codec is alive until audio flows. For bring-up, two DNP 0 Ω links let you switch the codec to I2C (software) control and read its registers back, as GuitarML's pedal does with its codec (see the [GuitarPedalSTM32 review](guitarpedalstm32-review.md)):

- **R77** joins pin 2 (DEMP in hardware mode, SDA in software mode) to `GPIO28_SDA`, and **R78** joins pin 1 (FMT, SCL) to `GPIO29_SCL`. GPIO28 and 29 are the RP2350's I2C0 SDA and SCL, and they also go to the expansion header J6.
- **To switch to I2C mode:** fit R77 and R78, fit R26 and R24 (10 kΩ pull-ups to `+3V3_CODEC`, which then serve as the I2C pull-ups), remove R27 and R25 (the pull-downs that set DEMP and FMT low), and tie MODE to ground: remove R20 and fit R21 as 0 Ω. The IFMD strap (pin 27) then sets the address bit.
- **Before relying on it,** confirm the MODE levels for I2C and SPI and the I2C address in SLAS533B (the mode-control table). The strap table above records "tied directly to DGND/VDD = I2C/SPI".
- Software mode also gives digital mute, attenuation and ADC high-pass control. Hardware mode stays the default, so Rev A doesn't depend on an I2C driver.

## Clocking: decided

Both codec sections need a **system clock in sync with the audio**: 256 × 48 kHz = **12.288 MHz**. The RP2350's 150 MHz clock doesn't divide down to that cleanly, and a fractional divider adds jitter, which turns into noise. So:

```text
12.288 MHz oscillator ──► SCKI1 + SCKI2
PCM3060 ADC (master, IFMD=HIGH) ──► BCK1/LRCK1 ──┬──► BCK2/LRCK2 (DAC slave)
                                                 └──► RP2350 PIO (I2S slave)
DOUT ──► RP2350 PIO in        RP2350 PIO out ──► DIN
```

- **One ~US$1 oscillator** clocks the whole codec. The ADC generates the bit/word clocks, and the DAC and RP2350 follow them. Every clock comes from one crystal, so nothing drifts.
- The **RP2350 runs as I2S slave**. A PIO program waits on BCK/LRCK edges (PIO handles this easily), and the CPU clock stays free at 150 MHz.
- Only 4 GPIOs are needed (BCK, LRCK, DOUT, DIN), plus 1 for RST.

## Mono vs stereo

Default: **mono in, mono out**. The codec is stereo anyway, so the PCB can route the second channel to pads or a jack later at almost no cost. Stereo effects (ping-pong delay, wide chorus) would need a stereo output jack. That's cheap to add now if you want it.

## Next: breadboard prototype parts

| Part | Qty | Source |
|---|---|---|
| Raspberry Pi Pico 2 (non-W) | 2 | Local electronics store |
| PCM3060PWR | 3 | DigiKey / Mouser (LCSC is cheaper but ships from China) |
| TSSOP-28 to DIP adapter boards | 3–5 | AliExpress / Amazon / local |
| 12.288 MHz 3.3 V crystal oscillator (DIP-8/DIP-14 can is easiest on a breadboard) | 2 | DigiKey / Mouser |
| TL072 op-amps (input buffer + output buffer). The PCB uses the TL072H; see the [op-amp choice](../analog-front-end.md#op-amp-choice-tl072h) | 4 | Tayda |
| 220 kΩ resistors (MODE strap), 4.7 µF + 10 µF + 0.1 µF caps | few | Tayda |
| 78L05 5 V regulator (9 V → 5 V for codec VCC and Pico 2 VSYS on the breadboard; the PCB uses the regulators in the [analog front end](../analog-front-end.md)) | 3 | Tayda |
| 1/4" jacks, 9 V supply, breadboard, jumpers | — | Tayda / local |

Firmware milestone 1: PIO I2S in → out passthrough at 48 kHz, then measure the noise floor with nothing plugged in.
