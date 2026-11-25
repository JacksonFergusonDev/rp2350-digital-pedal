# Enclosure

Status: **DECIDED 2026-11-25.** A **Hammond 1590DD**, used landscape (188 mm across the pedalboard, 119.5 mm deep), with every jack on the back edge. Tayda drills and UV-prints it. This replaces the 1590BB in the [project direction](direction.md).

## What we need

- Room on the lid for 6 encoders, 3 footswitches, 3 LEDs and the [3.12" 256×64 OLED](display.md), with enough space between controls to use them with a foot and fingers.
- As little pedalboard space as possible.
- Tayda drilling and UV printing, so the panel comes finished from the same layout as the PCB.

## Options

Dimensions are from the Hammond 1590 series table; inside dimensions are the largest board the walls accept.

| Enclosure | Outside (L × W) | Body depth, without lid | Verdict |
|---|---|---|---|
| 1590BB | 119 × 94 mm | about 30 mm | Too small: the 3.12" OLED module (100 mm) is wider than its 87 mm inside, and 6 knobs don't fit |
| 1590XX | 145 × 121 mm | 35 mm | Fits the OLED and 6 knobs, but 3 footswitches would sit about 45 mm apart, too close for a foot. Tayda showed every 1590XX out of stock on 2026-11-25 |
| **1590DD** | **188 × 119.5 mm (inside about 178 × 110 mm)** | **33 mm** | **Chosen.** 3 footswitches at 55 mm spacing, one row of 6 knobs, and the OLED |
| 1590D | 188 × 120 mm | 52 mm | Same footprint as the DD, but about 56 mm tall with the lid. The extra depth only adds weight and stomp height |

## Why landscape with top jacks

- **Footswitch spacing:** only the long side (188 mm) gives 3 footswitches about 55 mm apart, normal for commercial 3-switch pedals.
- **Board space:** side jacks add a plug of 30 to 40 mm on each side. A 1590BB with side jacks takes about 160 mm of board width, so the 1590DD with top jacks costs only about 25 mm more. Portrait would save width but take 188 mm of depth, crowding a second row of pedals.
- **Inside:** the side walls stay free, and the jacks can mount along the back edge of the main PCB.

## Layout

The to-scale [panel layout](../../hardware/panel/README.md) is generated from `hardware/panel/layout.toml` and checks spacing, collisions and foot room. From the back edge: the OLED at y = 24 mm, 6 encoders at y = 58 mm with 28 mm pitch, 3 LEDs at y = 80 mm and 3 footswitches at y = 98 mm with 55 mm pitch. On the back wall, from left to right seen from above: USB-C, DC, OUT R, OUT L, IN.

## Open items

- Confirm the inside dimensions and the lid's usable face against the Hammond 1590DD drawing and Tayda's drill template before the drill file is final.
- Set the PCB height so the encoder bushings, the OLED glass and the jack centres all line up inside the 33 mm body.
- Tayda's 1590DD template and artboard size, for the UV print.

## Sources

[Hammond 1590 series table](https://onlinecomponents.com/productfiles/mf-ham/39c-1590.pdf), [Hammond 1590D drawing](https://www.mouser.com/datasheet/2/177/1590D-66629.pdf), [RS 1590DD listing](https://nz.rs-online.com/web/p/general-purpose-enclosures/3439552), [RS 1590XX listing](https://uk.rs-online.com/web/p/general-purpose-enclosures/2333311).
