# KiCad project

Open `rp2350-digital-pedal.kicad_pro` in KiCad 10. The schematic is a **draft (Rev A)**: it follows the [analog front end](../../engineering/analog-front-end.md) and [codec decision](../../engineering/decisions/codec.md), but nobody has reviewed it in the editor yet, and nothing here has been built.

## Sheets

| Sheet | File | Status |
|---|---|---|
| Top level | `rp2350-digital-pedal.kicad_sch` | Sheet boxes only |
| Codec | `codec.kicad_sch` | Drafted: PCM3060 in hardware mode, 12.288 MHz oscillator, strap options, decoupling |
| Audio input | `audio_in.kicad_sch` | Drafted: input buffer, anti-alias filter, op-amp rail filter and VBIAS |
| Audio output | `audio_out.kicad_sch` | Drafted: left and right inverting output stages, spare op-amp section |
| Power | | Not started: 9 V barrel, USB-C boost, LP2985-50, 3.3 V LDO |
| MCU | | Not started: RP2350A, flash, PSRAM, crystal, USB, debug header |
| Bypass and jacks | | Not started: relays K1/K2, IN, OUT L, OUT R |
| Controls and UI | | Not started: OLED, encoder, pots, footswitches, LEDs |

## Conventions

- **Sheets connect through global labels and power symbols**, not sheet pins. Global labels: `I2S_*` (codec to RP2350), `CODEC_*` (codec pins used on other sheets), `FX_IN` and `FX_OUT_L/R` (to and from the bypass relays).
- **Net labels instead of long wires.** Each pin has a short stub with a label, so the sheets read as blocks. Two pins connect when their labels match.
- **Power nets:** `+9V` (diode-OR output), `+V_OPAMP` (about 8.7 V after the 47 Ω filter), `VBIAS` (about 4.35 V), `+5VA` (codec analog), `+3V3` (digital), `+3V3_CODEC` (codec digital after FB1), `GND` (one ground plane). The project symbol library `pedal.kicad_sym` holds the three custom power symbols.
- **DNP parts are fitting options** for bench changes: codec straps (R21, R23, R24, R26) and the +6 dB gain option (R6, C8).
- **Temporary PWR_FLAGs** on the codec and audio input sheets stand in for the regulators. Remove them once the Power sheet drives those rails.
- Passives are 0805 so they are easy to swap by hand. Each part has `Spec` (dielectric, voltage, tolerance) and, where known, `MPN` and `LCSC` fields for the PCBWay BOM.

## Checks

Run the electrical rules check from KiCad or the command line:

```bash
kicad-cli sch erc --severity-all hardware/kicad/rp2350-digital-pedal.kicad_sch
```

Expected until the MCU sheet exists: `I2S_DIN` and `I2S_DOUT` each appear on only one sheet, so ERC reports them as unconnected. The netlist was checked against the design notes pin by pin: 61 parts, no missing or merged nets.
