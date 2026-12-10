# MCU Circuit and GPIO Pin Map

Status: **DECIDED 2026-11-24** for Rev A. Updated 2026-12-09: U7 is an RP2354A with 2 MB flash in the package, and the external flash U8 is DNP (see the [RP2354 decision](rp2354.md)). The pin map is an invariant: firmware and the PCB layout both depend on it, so change it only with a PR that updates this record, the [MCU sheet](../../hardware/kicad/README.md) and the firmware together.

## MCU core circuit: copy Raspberry Pi's reference

The RP2350A, flash, crystal and core regulator are copied from Raspberry Pi's **RP2350A Minimal design R4-S1** (KiCad files, MIT licence, © 2026 Raspberry Pi Ltd), described in *Hardware design with RP2350* (Release 3, build 06a7f75e58a1). The guide warns that the internal switching regulator only behaves with their exact parts and layout (§2.1), so we don't redesign any of it.

| Block | Parts (our refs) | Source |
|---|---|---|
| Core regulator | L1 3.3 µH Abracon AOTA-B201610S3R3-101-T (polarity-marked), C49 4.7 µF at VREG_VIN, C53 4.7 µF on the 1.1 V output, R40 33 Ω + C54 4.7 µF filter on VREG_AVDD | Guide §2.1. Copy the reference layout block too, including the inductor orientation |
| Decoupling | 100 nF per IOVDD group and per DVDD pin, 10 µF bulk on 3.3 V | Guide §2.2.1. The KiCad symbol stacks the IOVDD and DVDD pins, so the sheet shows the caps as a group |
| Flash | 2 MB inside the RP2354A, on QSPI_SS. U8 W25Q128JVSIQ (16 MB) footprint kept as DNP for an RP2350A fallback. R41 10 kΩ pull-up DNP | Guide §3.1. See the [RP2354 decision](rp2354.md) |
| Crystal | ABM8-272-T3 12 MHz, 15 pF load caps, 1 kΩ series resistor on XOUT | Guide §4. Raspberry Pi tuned the circuit for this exact crystal at 3.3 V |
| USB | 27 Ω series resistors next to the chip | Guide §5.1 |
| Boot and reset | BOOTSEL button through 1 kΩ to QSPI_SS, RUN button through 1 kΩ to ground | Guide §3.1, §5.4 |
| Debug | JST-SH 3-pin SWD connector (Raspberry Pi Debug Probe pinout) | Guide §5.3 |
| ADC supply | ADC_AVDD tied to 3.3 V with its 100 nF, as in the reference | Reference schematic |

## Additions for the pedal

- **8 MB PSRAM** (APS6404L-3SQR-SN) shares the QSPI bus and uses **GPIO0 as chip select** (QMI CS1n). GPIO0 is the CS1-capable pin nearest the QSPI pins (guide §3.2). It needs a **10 kΩ pull-up (R42)** because GPIO0 is pulled low at power-up.
- **USB-C** (GCT USB4105-GF-A) for data and power: 5.1 kΩ on CC1 and CC2, USBLC6-2SC6 ESD protection, VBUS to the Power sheet.
- **33 Ω series resistor (R50)** on I2S_DIN at the RP2350, matching the series resistors at the codec's drivers.
- **CODEC_SCKI to GPIO20 (GPIN0)** through a DNP 0 Ω resistor (R51). If the ADC-master clock scheme fails, fit R51 and firmware can clock from the codec's 12.288 MHz. See the [codec decision](codec.md#schematic-options-rev-a).
- **OLED on SPI0** (5 pins) with 33 Ω series resistors R52 and R53 on clock and data. The 3.12" SSD1322 display has no I2C. See the [display decision](display.md). (Until 2026-11-25 this was I2C on GPIO2 and 3, for a smaller display.)
- **Panel inputs through three 74HC165 shift registers** on 3 pins, scanned by PIO: 6 encoders with push switches, 3 footswitches and 3 spares. See the [controls decision](controls.md).
- **2×6 expansion header** (J6) with the spare GPIOs (4, 5, 28 and 29; nets `GPIO28_SDA` and `GPIO29_SCL` since 2026-12-09, because DNP links R77 and R78 can join them to the codec's I2C pins, see the [codec decision](codec.md#i2c-control-option)), plus `EXP_TIP` and `EXP_RING` (GPIO26 and 27, the expression jack since 2026-11-26) brought out for probing, UART0 for debug output, and UART1 on GPIO4/5 for MIDI later. GPIO28 and 29 can be ADC inputs, for supply monitoring.
- **Filtered OLED supply** `+3V3_OLED` (FB2, C59, C61): see the [OLED supply decision](oled-supply.md).

## GPIO pin map

Pin functions are from the RP2350 datasheet (build f6dffdf503a8), Table 677. PIO can use any GPIO, so the I2S pins were chosen for layout and to keep PIO's input pins consecutive.

| GPIO | QFN pin | Net | Function | Why this pin |
|---|---|---|---|---|
| 0 | 2 | PSRAM_CS | QMI CS1n | One of three CS1-capable pins (0, 8, 19), nearest the QSPI pins |
| 1 | 3 | OLED_CS_N | OLED chip select | SPI0 CSn pin, driven as a GPIO |
| 2 | 4 | OLED_SCK | SPI0 SCK | Through R52 33 Ω |
| 3 | 5 | OLED_MOSI | SPI0 TX | Through R53 33 Ω |
| 4 | 7 | EXP_GPIO4 | UART1 TX (spare) | MIDI out later |
| 5 | 8 | EXP_GPIO5 | UART1 RX (spare) | MIDI in later |
| 6 | 9 | OLED_DC | OLED data or command | |
| 7 | 10 | OLED_RST_N | OLED reset, active low | |
| 8 | 12 | PANEL_LOAD_N | 74HC165 load, active low (PIO side-set) | Load and clock are consecutive for PIO side-set |
| 9 | 13 | PANEL_CLK | 74HC165 clock (PIO side-set) | |
| 10 | 14 | PANEL_DATA | 74HC165 serial data (PIO input) | 24 inputs: 6 encoders (A, B, push), 3 footswitches, 3 spares. Encoder E1's push (`ENC1_SW`) also enters BOOTSEL through D9 ([BOOTSEL decision](bootsel-access.md)) |
| 11 | 15 | LED_1 | Footswitch 1 LED | PWM for dimming |
| 12 | 16 | LED_2 | Footswitch 2 LED | PWM for dimming |
| 13 | 17 | RELAY_DRV | Both bypass relays (through the NPN drivers) | |
| 14 | 18 | OUTR_DETECT | OUT R jack switch | Mono sum to OUT L when OUT R is empty |
| 15 | 19 | BARREL_DETECT | 9 V barrel present | Firmware knows which supply is in use |
| 16 | 27 | UART0_TX | Debug UART | Expansion header |
| 17 | 28 | UART0_RX | Debug UART | Expansion header |
| 18 | 29 | OUT_MUTE | PhotoMOS output mute | Was a spare; see the [output mute decision](output-mute.md) |
| 19 | 31 | LED_3 | Footswitch 3 LED | PWM for dimming |
| 20 | 32 | MCU_GPIN0 | CLOCK GPIN0 (optional) | Clock-input pin, through DNP R51 |
| 21 | 33 | I2S_BCK | PIO input | BCK, LRCK and DOUT are consecutive (21 to 23), so one PIO `in` mapping covers them |
| 22 | 34 | I2S_LRCK | PIO input | |
| 23 | 35 | I2S_DOUT | PIO input (codec to RP2350) | |
| 24 | 36 | I2S_DIN | PIO output (RP2350 to codec) | Through R50 |
| 25 | 37 | CODEC_RST_N | Codec reset, active low | Held low by R28 until firmware releases it |
| 26 | 40 | EXP_TIP | ADC0 | Expression and aux jack J8, tip (added 2026-11-26, see [controls](controls.md#decision-an-expression-and-aux-jack-on-rev-a-2026-11-26)) |
| 27 | 41 | EXP_RING | ADC1 | Expression and aux jack J8, ring |
| 28 | 42 | EXP_GPIO28 | ADC2 (spare) | Expansion header |
| 29 | 43 | EXP_GPIO29 | ADC3 (spare) | Expansion header |

The codec signals (GPIO20 to 25) and the spare ADC pins (GPIO26 to 29) sit on the same side of the QFN, so the codec can sit on that side in the analog area. QSPI and USB sit on the opposite corner, next to the regulator.

## Open items

- Confirm the pin-side assumption against the QFN-60 footprint during placement, and swap GPIOs within the panel group if routing is easier. Update this table when you do.
- Recalculate the USB trace geometry for PCBWay's 4-layer stackup (guide §5.1 assumes a 2-layer 1 mm board). See the [PCB stackup](pcb-stackup.md).
