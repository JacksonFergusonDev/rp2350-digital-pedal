# Preliminary BOM

[preliminary-bom.csv](preliminary-bom.csv) lists the parts PCBWay would place on the board, in the columns PCBWay asks for (designator, quantity, manufacturer part number, package, SMD or through-hole). It exists to check sourcing and estimate assembly cost before the schematic is drawn. Designators and passive values are provisional until schematic capture, and the final BOM will be exported from KiCad.

Panel parts are not on it: the 1/4" and DC jacks, pots, encoder, footswitches, LEDs and the OLED module come from Tayda and AliExpress and are hand-soldered or wired, as the [direction decision](../../engineering/decisions/direction.md) describes.

## Parts with sourcing risk

| Part | Status (2026-11-23) |
|---|---|
| RP2350A | Stocked at LCSC (C42411118) and DigiKey, about US$1.10–1.70 |
| APS6404L-3SQR-SN PSRAM | LCSC stock varies (C5333729); Mouser lists high stock |
| PCM3060PWR codec | Stocked at LCSC (C2651841), about US$3–5 |
| 12.288 MHz oscillator | Several 3225 CMOS parts at LCSC, such as JGHC O3212288153350 (C437124) |
| HFD2/005-M relay | Only latching variants (-L1/-L2) confirmed at LCSC; the non-latching suffix needs checking, with Panasonic TQ2-5V as the alternative |
