# Op-amp Selection

Status: **DECIDED 2026-11-24: TI TL072H** (TL072HIDR, SOIC-8) for U1 and U5. This replaces the classic TL072 from the first pass of the [analog front end](../analog-front-end.md).

## What we need

- Two dual op-amps on a **single 8.7 V rail** (`+V_OPAMP`) with a 4.35 V bias: one input buffer, two output stages and one spare section.
- **Input range down near ground.** At codec full scale (3 Vp-p) the input buffer's inputs swing from 2.85 V to 5.85 V, so the op-amp must accept inputs within about 3 V of its negative rail.
- High input impedance (JFET or CMOS) for the guitar buffer, and noise low enough that the codec sets the noise floor.
- SOIC-8, cheap and stocked at LCSC so PCBWay can source it.

## The problem with the classic TL072

The first pass picked the TL072 and claimed its input stayed "far from the phase-reversal region near the negative rail". TI's datasheet (SLOS080W, July 2025) shows that was wrong:

| | Classic TL072 (TL072CDR, §5.8) | TL072H (TL072HIDR, §5.7) |
|---|---|---|
| Specified supply | ±15 V only | 4.5 V to 40 V |
| Input common-mode range | ±11 V min on ±15 V, so 4 V above the negative rail (3 V typ) | (V−) + 1.5 V to V+ |
| Output swing from each rail, 10 kΩ load | 1.5 V typ, 3 V max on ±15 V | 0.1 V typ, 0.2 V max (40 V supply) |
| Noise density, SOIC package | 37 nV/√Hz at 1 kHz, 21 nV/√Hz at 10 kHz | Same |
| Pinout and footprint | Standard dual op-amp, SOIC-8 | Same |

- At full scale the buffer input reaches **2.85 V above ground**. That's below the classic part's guaranteed 4 V, and the classic part isn't specified on an 8.7 V single supply at all.
- The TL072H is specified on our supply, accepts inputs from **1.5 V** above ground (1.35 V of margin at codec full scale), and swings its output close to both rails.
- The buffer therefore handles about **5.7 Vp-p** before its input range runs out, so the **codec still clips first** (3 Vp-p), where firmware can see it.

## Options considered

| Option | Verdict |
|---|---|
| **Switch to TL072H** | **Chosen.** In spec on our rail, drop-in pinout and footprint, same cost class |
| Keep the TL072 and raise VBIAS | Rejected. The classic part still isn't specified at 8.7 V, so any margin is a guess from typical curves |
| Low-noise op-amp (OPA1678, OPA1642) | Not needed now. See noise below. Revisit only if Rev A measurements show audible hiss |

Only U1A strictly needs the wider input range: the output stages and the spare section hold their inputs at the 4.35 V bias. U5 uses the TL072H anyway, so the BOM has one op-amp line.

## Noise correction

The first-pass noise budget used **18 nV/√Hz**, a figure TI now quotes only for the PS and NS packages. The SOIC part we use is **37 nV/√Hz at 1 kHz and 21 nV/√Hz at 10 kHz**. Integrated from 20 Hz to 20 kHz with a 1/f fit to those two points (white noise 18.4 nV/√Hz, corner about 3 kHz), all **calculated, not measured**:

| Path | First pass (18 nV/√Hz) | Corrected (TL072H, SOIC) |
|---|---|---|
| Input chain (ADC + buffer + R2, R7) | 98.8 dB | 98.6 dB |
| Output stage (DAC × 0.75 + noise gain 1.75 + R8, R9) | 101.5 dB | 100.4 dB |
| End to end | 96.9 dB | **96.4 dB** |

The codec's ADC still sets the input noise floor. A low-noise op-amp would gain about 2.5 dB in the output stage but well under 1 dB end to end. The full budget is in the [analog front end](../analog-front-end.md#6-noise-and-level-budget-calculated).

## Open items

- Confirm LCSC stock for TL072HIDR before the PCBWay BOM review.
- Measure the noise floor on Rev A and compare with the 96.4 dB calculation.
