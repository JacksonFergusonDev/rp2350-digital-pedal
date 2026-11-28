# PCB Stackup: 4 Layers

Status: **DECIDED 2026-11-24.** Rev A is a 4-layer board.

## What we need

- A low-impedance, unbroken ground under both the analog section and the digital section, so return currents from the RP2350, flash, PSRAM, OLED and relays don't flow through the analog ground.
- Room to route a 0.4 mm-pitch QFN-60, two QSPI memories, USB, the codec and the panel parts on a board about the size of a 1590BB lid.

## Evidence

- In a Daisy pedal noise comparison, a 4-layer SMD board was the quietest, and a through-hole board the noisiest. The digital noise in that comparison came from current spikes at the audio block rate lifting the ground. See the [reference projects](../reference-projects.md#noise-from-the-digital-side).
- Raspberry Pi's minimal RP2350 design is 2-layer, but they say that was a cost trade-off, accepting less decoupling and longer return paths (*Hardware design with RP2350*, §2.2.1).

## Decision

| Layer | Use |
|---|---|
| L1 (top) | Components and most signal routing |
| L2 | **Solid ground plane**, unbroken under the codec, op-amps and RP2350 |
| L3 | Power pours (3.3 V, 5 VA, 9 V, op-amp rail) and slow signals |
| L4 (bottom) | Remaining signals, with ground fill stitched to L2 |

- One ground, not split planes. Keep analog and digital parts in separate areas, and route so digital return currents never pass under the analog area (see the [analog front end layout rules](../analog-front-end.md#7-layout-rules-for-the-pcb-later)).
- The core regulator block follows Raspberry Pi's layout. Keep copper out from under L1 (the inductor), as Torvalds did on his RP2354 board.
- **USB traces:** Raspberry Pi's 0.8 mm / 0.15 mm geometry assumes a 2-layer 1 mm board. On 4 layers the ground on L2 is much closer, so the USB pair gets recalculated for PCBWay's stackup (narrower traces for 90 Ω differential).

## Cost

4-layer fabrication costs more than 2-layer at PCBWay. The difference goes on the quote alongside assembly, and the sponsorship covers fabrication. Confirm with the real quote after layout.

## Open items

- Get PCBWay's standard 4-layer stackup (layer thicknesses, prepreg) and calculate the USB pair geometry from it.
