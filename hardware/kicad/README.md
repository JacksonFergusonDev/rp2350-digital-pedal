# KiCad project

Open `rp2350-digital-pedal.kicad_pro` in KiCad 10. The schematic is a **draft (Rev A)**: it follows the [analog front end](../../engineering/analog-front-end.md) and [codec decision](../../engineering/decisions/codec.md), but nobody has reviewed it in the editor yet, and nothing here has been built.

## Sheets

| Sheet | File | Status |
|---|---|---|
| Top level | `rp2350-digital-pedal.kicad_sch` | Sheet boxes only. All 8 sheets are drafted |
| Codec | `codec.kicad_sch` | Drafted: PCM3060 in hardware mode, 12.288 MHz oscillator, strap options, decoupling |
| Audio input | `audio_in.kicad_sch` | Drafted: input buffer, anti-alias filter, op-amp rail filter and VBIAS |
| Audio output | `audio_out.kicad_sch` | Drafted: left and right 2-pole output filters, spare op-amp section, PhotoMOS output mute |
| Power | `power.kicad_sch` | Drafted: barrel input with PTC and TVS, TPS61085 USB boost, diode-OR, barrel detect, TPS563208 3.3 V buck, LP2985-50. See the [power decision](../../engineering/decisions/power.md) |
| MCU | `mcu.kicad_sch` | Drafted: RP2354A (2 MB flash in package) on the RP2350A core from Raspberry Pi's minimal design, DNP fallback flash U8, PSRAM, crystal, USB-C data, SWD, expansion header. Pin map in the [MCU decision](../../engineering/decisions/mcu.md) |
| Bypass and jacks | `bypass.kicad_sch` | Drafted: HFD27 relays K1/K2 and drivers, IN, OUT L and OUT R jacks, OUT R ring detect, chassis bond H1. See the [bypass decision](../../engineering/decisions/bypass.md) |
| Controls and UI | `controls.kicad_sch` | Drafted (A2 sheet): 74HC165 chain U13 to U15 with 10k/10k/10n input filters, encoders SW3 to SW8, footswitch connector J9, LEDs D12 to D14, OLED connector J10, expression jack J8 with ESD clamps. See the [controls decision](../../engineering/decisions/controls.md) |

## Conventions

- **Sheets connect through global labels and power symbols**, not sheet pins. Global labels: `I2S_*` (codec to RP2350), `CODEC_*` (codec pins used on other sheets), `FX_IN` and `FX_OUT_L/R` (to and from the bypass relays), the panel signals from the MCU (`OLED_*`, `PANEL_*`, `ENC1_SW`, `LED_*`, `EXP_TIP`, `EXP_RING`, `RELAY_DRV`, `OUTR_DETECT`, `BARREL_DETECT`), and the output mute (`OUT_MUTE`, `OUT_L_JACK`, `OUT_R_JACK`).
- **Net labels instead of long wires.** Each pin has a short stub with a label, so the sheets read as blocks. Two pins connect when their labels match.
- **Power nets:** `+9V` (diode-OR output), `+V_OPAMP` (about 8.7 V after the 47 Ω filter), `VBIAS` (about 4.35 V), `+5VA` (codec analog), `+3V3` (digital), `+3V3_CODEC` (codec digital after FB1), `+1V1` (RP2350 core, from its internal regulator), `+3V3_OLED` (OLED supply after FB2), `VBUS` (USB 5 V), `GND` (one ground plane). The project symbol library `pedal.kicad_sym` holds the four custom power symbols.
- **DNP parts are fitting options** for bench changes: codec straps (R21, R23, R24, R26), the +6 dB gain option (R6, C8), the flash chip-select pull-up (R41), the codec clock to GPIN0 (R51), and the external flash U8 with C55 (fit only with an RP2350A instead of the RP2354A).
- **U7 uses KiCad's RP2350A symbol** with the value and MPN set to RP2354A. KiCad's RP2354A symbol is an alias with identical pins that the command-line rules check flags as a library mismatch.
- **PWR_FLAGs** sit on the Power sheet for `+9V`, `+3V3` and `GND` (rails driven through diodes or an inductor), and on the MCU sheet for `VBUS`, `+1V1` and `VREG_AVDD`.
- Analog and codec passives are 0805 so they are easy to swap by hand. Parts around the RP2350 are 0402, as in Raspberry Pi's reference, because the 0.4 mm QFN pitch leaves no room for larger ones. Each part has `Spec` (dielectric, voltage, tolerance) and, where known, `MPN` and `LCSC` fields for the PCBWay BOM.

## Third-party design

The RP2350A core on the MCU sheet (regulator, decoupling, flash, crystal, USB termination, boot and reset) is adapted from Raspberry Pi's RP2350A Minimal design R4-S1, Copyright (c) 2026 Raspberry Pi Ltd, under the MIT licence. The notice is in [LICENSES/MIT-RaspberryPi-Minimal.txt](../../LICENSES/MIT-RaspberryPi-Minimal.txt). MIT is compatible with this project's CERN-OHL-S-2.0.

## Checks

Run the electrical rules check from KiCad or the command line:

```bash
kicad-cli sch erc --severity-all hardware/kicad/rp2350-digital-pedal.kicad_sch
```

ERC reports no violations. The netlist was checked against the design notes pin by pin: 241 parts, no missing or merged nets. Still to do: the review in the KiCad editor, and the footprints marked TBD or "verify" (REAN NYS216 jacks, the Alpha encoder pattern).
