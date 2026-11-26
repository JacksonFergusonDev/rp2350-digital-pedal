# Display

Status: **DECIDED 2026-11-25.** A **3.12" 256×64 white OLED with the SSD1322 controller**, on SPI. This replaces the 2.42" SSD1309 proposed on 2026-11-24, which was the best fit for the 1590BB. The move to the [1590DD](enclosure.md) made room for the larger display.

## What we need

- **Readable from standing height.** A floor pedal is read from about 1.2 to 1.5 m away. Text about 3.5 mm tall is comfortable at that distance, and parameter values should be bigger.
- **Labels for 6 knobs.** The [controls](controls.md) are one row of 6 encoders, so the screen should show 6 parameters side by side in knob order.
- **Fits the 1590DD lid** above the encoder row without crowding the knobs or footswitches. The [panel layout](../../hardware/panel/README.md) checks this.
- Good contrast on a dark stage, and acceptable in daylight.
- Quiet: see the [OLED supply decision](oled-supply.md).

## Decision

- **Module:** Tayda A-8537, 3.12" 256×64 white OLED, SSD1322, 7-pin header, 3.0 to 5.0 V supply, 100 × 33.5 × 6.3 mm (Tayda listing, US$13.99). Active area 76.8 × 19.2 mm, 0.30 mm pixel pitch.
- **Look:** white on true black. On a black enclosure the screen edge disappears, and only the text glows. 16 grey levels give smooth, anti-aliased fonts.
- **Screen layout:** a title line in an 8-pixel font (2.4 mm), and 6 columns with values in a 16-pixel font (4.8 mm) and labels in 8 pixels. The panel drawing shows this at true size.
- **Interface: 4-wire SPI.** The SSD1322 has no I2C, and a 7-pin module is the SPI version: SCK, MOSI, CS, DC and reset. Pins: `OLED_CS_N` GPIO1, `OLED_SCK` GPIO2 (SPI0 SCK), `OLED_MOSI` GPIO3 (SPI0 TX), `OLED_DC` GPIO6, `OLED_RST_N` GPIO7, with 33 Ω series resistors R52 and R53 on the clock and data lines at the RP2350. See the [pin map](mcu.md#gpio-pin-map).
- **Frame time (calculated):** a full 256×64 frame at 4 bits per pixel is 8 KB. At a 10 MHz SPI clock that's about 6.6 ms, so smooth animation is possible, sent by DMA with no CPU load.
- **Mounting:** the module is fixed under the lid window and connects to the main PCB by a cable, so neither the PCB height nor its layout depends on the module's undocumented hole positions. See [panel parts](panel-parts.md#mounting-pcb-mount-most-panel-parts-recommended).

## Sourcing

Tayda listed only 3 in stock on 2026-11-25, and the module is unbranded with no datasheet. Still 3 on 2026-11-26. Buy 2 (one spare, because it's the most fragile panel part and the fallback costs about 3 times as much) in the single Tayda order, if they're still in stock.

If it runs out, the documented alternative is the **Newhaven NHD-3.12-25664UC series** (about US$42 to 46 at DigiKey), which uses the same SSD1322 and the same active area, so the firmware and the window are unchanged. Its module outline differs (88 mm or wider, 20-pin header), so only its cable would change.

## Options compared

| Option | Active area | Pixel pitch | Module | Interface | Verdict |
|---|---|---|---|---|---|
| 0.96" 128×64 mono OLED, SSD1306 (Tayda A-7007) | 21.7 × 10.9 mm | 0.17 mm | 25.2 × 26.2 mm | I2C | Text too small to read from standing |
| 2.42" 128×64 mono OLED, SSD1309 ([Waveshare](https://www.waveshare.com/2.42inch-oled-module.htm)) | 55.0 × 27.5 mm | 0.40 mm | 61.5 × 39.5 mm | SPI or I2C | Best for a 1590BB, but only 128 pixels across for 6 parameters |
| **3.12" 256×64 grayscale OLED, SSD1322 (Tayda A-8537)** | **76.8 × 19.2 mm** | **0.30 mm** | **100 × 33.5 mm** | **SPI** | **Chosen** |
| 2.8" 320×240 colour IPS LCD, ST7789 class | 57.6 × 43.2 mm | 0.18 mm | about 69.2 × 50 mm glass | SPI | Fits only with 18 mm knobs and tighter spacing ([variant drawing](../../hardware/panel/panel-layout-ips.svg)) |
| 3.5" 480×320 colour IPS LCD, ST7796 or ILI9488 | 73.4 × 49.0 mm | 0.15 mm | about 84 × 55 mm or larger | SPI | Doesn't fit above the encoder row in a 119.5 mm deep lid |
| Bar-type IPS LCD (for example 2.9" 376×960) | wide strips | | | Mostly parallel RGB | Would suit a row of 6 knobs, but parallel RGB needs about 20 pins and a frame buffer larger than the RP2350's RAM |

## Why not colour IPS

The 2.8" IPS was the real alternative. It gives colour and smooth graphics, but in this layout:

- It's narrower (58 mm against 77 mm visible), so 6 values side by side get cramped, and it suits 2 rows of 3 better than the single row of knobs.
- Its backlight makes black look grey on a dark stage and shows the screen's outline.
- It needs 18 mm knobs and every row pushed toward the player, leaving 3.3 mm between the window and the nearest knob.
- A 150 KB frame buffer and a 320×240 UI mean more firmware and RAM.

## Burn-in

Passive-matrix OLEDs age with cumulative on-time, and static content (labels, status bars) can leave ghost images. No module here publishes a lifetime figure. Mitigations in firmware: dim after a period with no input, blank or invert periodically, shift the layout by a pixel now and then, and avoid permanently lit bars.

## Open items

- When the module arrives, confirm the header pinout (expected GND, VCC, SCK, MOSI, RES, DC, CS), the mounting holes and where the active area sits on the glass. Then fix the window position in `hardware/panel/layout.toml`.
- Measure its supply current at full white and the SPI clock it accepts (the SSD1322's serial timing allows about 10 MHz).
- Draw the OLED connector on the Controls sheet.

## Sources

[Tayda 3.12" OLED (A-8537)](https://www.taydaelectronics.com/3-12-inch-oled-white-character-display-module-7pins.html), [Newhaven NHD-3.12-25664UCB2 at DigiKey](https://www.digikey.com/en/products/detail/newhaven-display-intl/NHD-3-12-25664UCB2/2640785), [Waveshare 2.42" OLED](https://www.waveshare.com/2.42inch-oled-module.htm), [4DLCD 28320240 IPS datasheet](https://www.mouser.com/datasheet/2/451/4DLCD_28320240_IPS_Series_Datasheet_R_1_5-2448695.pdf), [DM-TFT35-431 datasheet](https://cdn.shopify.com/s/files/1/0264/7629/files/DM-TFT35-431_Datasheet.pdf), [Newhaven bar-type IPS displays](https://www.mouser.hk/new/newhaven-display/newhaven-bar-type-ips-tft-displays), [Applied-EE SSD1306 notes on burn-in](https://applied-ee.github.io/embedded/docs/screens-displays/oled-graphic-displays/ssd1306-basics/).
