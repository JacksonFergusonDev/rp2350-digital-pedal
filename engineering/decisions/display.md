# Display

Status: **PROPOSED 2026-11-24.** Recommendation: a **2.42" 128×64 white OLED (SSD1309)**, replacing the 0.96" module on the [panel parts](panel-parts.md) shortlist. It becomes a decision when you pick. Prices are US$ as listed on 2026-11-24.

## What we need

- **Readable from standing height.** A floor pedal is read from about 1.2 to 1.5 m away. Text about 3.5 mm tall is comfortable at that distance, and parameter values should be bigger.
- **Fits the 1590BB.** The inside of the enclosure is about 112.7 × 87.2 × 29.8 mm (Hammond 1590BB drawing). The display shares the lid with 4 knobs, an encoder, 2 footswitches and 2 LEDs, so its module needs to be under about 70 mm wide and 45 mm tall.
- Good contrast on a dark stage, and acceptable in daylight.
- Few RP2350 pins. The [pin map](mcu.md#gpio-pin-map) gives the display I2C on GPIO2 and GPIO3. GPIO1, 4, 5 and 19 are spare (4 and 5 are reserved for MIDI).
- Quiet: see the [OLED supply decision](oled-supply.md).

## Options

| Option | Active area | Pixel pitch | Module size | Interface | Price | Fits 1590BB |
|---|---|---|---|---|---|---|
| 0.96" 128×64 mono OLED, SSD1306 (Tayda A-7007) | 21.7 × 10.9 mm | 0.17 mm | 25.2 × 26.2 mm | I2C | 1.59 | Yes |
| 1.3" 128×64 mono OLED, SH1106 (various) | about 29.4 × 14.7 mm | 0.23 mm | about 35 × 33 mm | I2C or SPI | about 5 to 20 | Yes |
| 1.5" 128×128 grayscale OLED, SSD1327, 16 levels ([Waveshare](https://www.waveshare.com/1.5inch-oled-module.htm)) | 26.9 × 26.9 mm | 0.21 mm | 44.5 × 37.0 mm | SPI or I2C | not checked | Yes |
| 1.5" 128×128 colour OLED, SSD1351 ([Waveshare](https://www.waveshare.com/1.5inch-RGB-OLED-Module.htm)) | 26.9 × 26.9 mm | 0.21 mm | 44.5 × 37.0 mm | SPI only | about 21 (eBay) | Yes |
| **2.42" 128×64 mono OLED, SSD1309 ([Waveshare](https://www.waveshare.com/2.42inch-oled-module.htm), white or yellow)** | **55.0 × 27.5 mm** | **0.40 mm** | **61.5 × 39.5 mm** | **SPI (default) or I2C** | **12.99** (Tayda A-7502: 9.50, out of stock until 2026-12-03) | **Yes** |
| 2.08" 256×64 grayscale OLED, SH1122 ([DisplayModule](https://www.displaymodule.com/products/2-08-inch-oled-graphic-monochrome-display-256x64-with-spi), [BuyDisplay](https://www.buydisplay.com/blue-grayscale-2-08-inch-oled-display-module-256x64-arduino-raspberry-pi)) | 51.2 × 12.8 mm | 0.20 mm | about 72.5 × 27.3 mm | SPI | not checked | Yes, but wide and short |
| 3.12" 256×64 grayscale OLED, SSD1322 (Tayda A-8537 at 13.99; [Newhaven NHD-3.12-25664UCB2](https://www.digikey.com/en/products/detail/newhaven-display-intl/NHD-3-12-25664UCB2/2640785) about 42 to 46) | 76.8 × 19.2 mm | 0.30 mm | Tayda 100 × 33.5 mm; panels 88 mm or wider | SPI | 13.99 to 46 | **No**: wider than the 87 mm inside width |
| 2.0" 240×320 colour IPS LCD, ST7789 ([Waveshare](https://www.waveshare.com/2inch-LCD-Module.htm)), for comparison | 30.6 × 40.8 mm | 0.13 mm | 58.0 × 35.0 mm | SPI only | about 14 | Yes |

## What the pixel pitch means in practice

Text height is roughly the font's pixel height times the pixel pitch:

| Display | 8 px font | 16 px font | 24 px font |
|---|---|---|---|
| 0.96" (0.17 mm) | 1.4 mm | 2.7 mm | 4.1 mm (only 2.5 lines fit) |
| 1.3" (0.23 mm) | 1.8 mm | 3.7 mm | 5.5 mm |
| **2.42" (0.40 mm)** | **3.2 mm** | **6.4 mm** | **9.6 mm** |
| 2.0" IPS (0.13 mm) | 1.0 mm | 2.0 mm | 3.1 mm (but 240 × 320 pixels to spend) |

On the 2.42", the smallest usable font is already readable from standing, so one screen can show an effect name, several parameter labels and one large value. On the 0.96", the same screen means squinting down at the pedal.

## Recommendation: 2.42" SSD1309, white

- **About 2.5 times the size of the 0.96" in each direction** (55 mm wide against 22 mm), at the same 128×64 resolution. That's the biggest readability gain available inside a 1590BB.
- **Monochrome OLED:** true black on a dark stage, high contrast, and simple 1 KB frames that the firmware and I2C handle easily. White reads best; yellow is the alternative.
- **Documented:** Waveshare publishes the SSD1309 driver, the dimensions and an outline drawing (wiki linked from the product page), which fixes the batch-variation problem of the unbranded 0.96" modules.
- **Mounts on a cable:** the module has a 7-pin MX1.25 connector, so it can sit on standoffs against the lid window and plug into the main PCB. The PCB height is then free of the display, which simplifies the mechanical stack.
- **Interface:** keep **I2C** (no pin map change) by moving the module's mode resistors as Waveshare documents. At 400 kHz a full frame takes about 25 ms, enough for a menu. If smoother animation matters later, SPI fits in the spare pins: SCK GPIO2, MOSI GPIO3, CS GPIO1, DC GPIO19, and reset from an RC. GPIO4 and GPIO5 stay free for MIDI.
- **Cost:** US$12.99 against US$1.59. The price difference is small next to the rest of the pedal.

## Why not the others

- **3.12" 256×64:** the best-looking option, but every module or panel found is at least 88 mm wide, and the 1590BB is about 87 mm wide inside. It needs a bigger enclosure (for example a 1590XX).
- **2.08" 256×64:** more pixels across, but only 12.8 mm tall, so text is no bigger than on a 1.3". Grayscale also means 8 KB frames and SPI.
- **1.5" colour or grayscale OLED:** colour coding is nice, but 27 mm is not much bigger than a 1.3", and SPI only (colour) or a 16-level frame (grayscale) adds firmware cost for little readability.
- **2.0" IPS LCD:** the richest UI (colour, 240×320, no burn-in, readable in sunlight), but its backlight makes black look grey on a dark stage. A 150 KB framebuffer and SPI-only drive mean more firmware and RAM. It's the alternative to choose if you want a colour UI.

## Burn-in

Passive-matrix OLEDs age with cumulative on-time, and static content (labels, status bars) can leave ghost images over time. No module here publishes a lifetime figure for hobby use. Mitigations in firmware: dim after a period with no input, blank or invert periodically, shift the layout by a pixel now and then, and avoid permanently lit bars. These are the same guidelines Waveshare and the SSD1306 references give.

## Open items

- Pick: 2.42" white (recommended), 2.42" yellow, or the 2.0" IPS if you'd rather have colour.
- Then update the panel parts shortlist and the Controls sheet. For I2C, record the module's mode-resistor change in the build notes.
- Confirm the outline drawing and the window position from Waveshare's wiki before PCB placement.

## Sources

[Hammond 1590BB drawing (Farnell)](https://www.farnell.com/cad/2238473.pdf), [Waveshare 2.42" OLED](https://www.waveshare.com/2.42inch-oled-module.htm), [Waveshare 1.5" OLED](https://www.waveshare.com/1.5inch-oled-module.htm), [Waveshare 1.5" RGB OLED](https://www.waveshare.com/1.5inch-RGB-OLED-Module.htm), [Waveshare 2" LCD](https://www.waveshare.com/2inch-LCD-Module.htm), [Tayda 3.12" OLED](https://www.taydaelectronics.com/3-12-inch-oled-white-character-display-module-7pins.html), [DisplayModule 2.08" OLED](https://www.displaymodule.com/products/2-08-inch-oled-graphic-monochrome-display-256x64-with-spi), [Newhaven NHD-3.12-25664UCB2 at DigiKey](https://www.digikey.com/en/products/detail/newhaven-display-intl/NHD-3-12-25664UCB2/2640785), [Applied-EE SSD1306 notes on burn-in](https://applied-ee.github.io/embedded/docs/screens-displays/oled-graphic-displays/ssd1306-basics/).
