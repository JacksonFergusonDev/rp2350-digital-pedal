# Bill of materials

[rev-a-bom.csv](rev-a-bom.csv) is the Rev A BOM, exported from the KiCad schematic on 2026-11-26 and grouped by value, footprint and part number. It's for PCBWay's sourcing check and assembly quote. DNP fitting options and the test pads (bare copper, nothing to place) are left out. Updated by hand on 2026-12-09 for the electrolytic coupling caps.

- **Assembly column:** "PCBWay" parts are placed by PCBWay. "Customer (hand-soldered)" parts are the panel parts from Tayda (the 6 encoders, the 4 jacks and the 3 LEDs), which have to line up with the enclosure holes.
- **Not on the PCB, so not listed:** the footswitches, the DC jack, the OLED module, knobs and bezels. They connect by cable to J9, J3 and J10.
- **Still provisional:** a few footprints are missing or marked "verify" (U2, U3, U4, the relays, the jacks and the encoders) until the footprint step. Generic passives have a value and spec but no part number, so PCBWay can pick stocked equivalents. F1, L2 and L3 have specs but no part chosen yet.

[preliminary-bom.csv](preliminary-bom.csv) is the earlier estimate made before schematic capture. Its designators no longer match the schematic; it's kept only for its sourcing notes.

## Parts with sourcing risk

| Part | Status |
|---|---|
| RP2354A | LCSC C41378174; cached pages disagree on stock (900 or none) as of 2026-12-09. Fallback: RP2350A (C42411118, 3,000+ in stock) plus the W25Q128 on U8. See the [RP2354 decision](../../engineering/decisions/rp2354.md) |
| APS6404L-3SQR-SN PSRAM | LCSC stock varies (C5333729); Mouser lists high stock (2026-11-23) |
| PCM3060PWR codec | Stocked at LCSC (C2651841), about US$3–5 (2026-11-23) |
| 12.288 MHz oscillator | Several 3225 CMOS parts at LCSC, such as JGHC O3212288153350 (C437124) |
| HFD27/009-S relay | LCSC C154952. Recheck stock before ordering |
| TL072HIDR op-amp | The newer H die is required (input range on a single 8.7 V rail). Confirm the H suffix is what gets sourced, not the classic TL072 |
