# Output Filter

Status: **DECIDED 2026-11-24.** Each output stage becomes a 2-pole multiple-feedback low-pass at 54 kHz, replacing the first pass's 1-pole filter at 45 kHz.

## What we need

- Remove the PCM3060 DAC's out-of-band noise. A delta-sigma DAC pushes its quantisation noise above the audio band, and that noise has to be filtered before it reaches the op-amp and the amp.
- Keep the gain of −0.75 (DAC 4 Vp-p → 3 Vp-p, unity end to end) and a flat audio band.

## Evidence

- **TI says the built-in filter isn't enough.** The PCM3060's output amplifiers include an RC filter, but TI writes that it "is not enough to attenuate the out-of-band noise to an acceptable level for many applications" and recommends an external low-pass (SLAS533B, DAC output section).
- **TI's single-ended example is almost our circuit.** SLAS533B Figure 34c (VCOM-biased single-supply output with LPF): R1 10 kΩ, R2 7.5 kΩ, R3 750 Ω, C1 3300 pF, C2 470 pF, gain 0.75, corner 54 kHz. The first pass had R1, R2 and C2 but not R3 and C1, which left it as a single pole.
- **The Daisy Seed Rev7 (PCM3060) had this problem.** Users measured about 225 to 234 µVrms output noise against 19 to 40 µVrms on earlier Seeds, and an extra RC low-pass at the codec output fixed it in a Terrarium build. Sources are in the [reference projects](../reference-projects.md#codec-and-analog).

## Options considered

| Option | Verdict |
|---|---|
| **TI's 2-pole multiple-feedback filter (Figure 34c values)** | **Chosen.** Two parts per channel, TI-specified values, keeps the gain and the inverting stage |
| Passive RC before the op-amp (the Daisy forum fix, 3.3 kΩ + 2.2 nF, about 22 kHz) | Rejected. A single pole that low starts to cut the top of the audio band, and it loads the DAC differently from TI's design |
| Keep the 1-pole filter | Rejected: this is what the Daisy Rev7 complaints point at |

## Calculation

For the multiple-feedback low-pass with R1 = 10 kΩ (R8), R2 = 7.5 kΩ (R9), R3 = 750 Ω (R19), C1 = 3.3 nF (C18), C2 = 470 pF (C6):

- Gain = −R2 / R1 = **−0.75**
- fc = 1 / (2π √(R2 R3 C1 C2)) = **53.9 kHz**
- Q = √(C1 C2 R2 R3) / (C2 (R2 + R3 + R2 R3 / R1)) = **0.71**, close to Butterworth, so the passband stays flat

The extra 750 Ω adds negligible noise next to the 10 kΩ and 7.5 kΩ resistors. The calculated output dynamic range stays about 100 dB; Rev A measurement will confirm it.

## Schematic

Left: R19 750 Ω and C18 3.3 nF C0G. Right: R33 and C19. Topology: R8 runs from the coupling capacitor to node A. C18 goes from node A to ground, R9 from node A to the op-amp output, and R19 from node A to the inverting input. C6 runs from the inverting input to the output.

## Open items

- Measure the output noise and the 20 kHz response on Rev A.
