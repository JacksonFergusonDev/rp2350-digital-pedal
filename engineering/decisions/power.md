# Power Circuit

Status: **DECIDED 2026-11-25** for Rev A. This is the circuit behind the [power decision](../analog-front-end.md#1-power-decided-9-v-barrel--usb-c-either-one-runs-the-whole-pedal) (9 V barrel or USB-C, either one runs the whole pedal). Three parts changed from that first plan: a buck replaces the 3.3 V LDO, a TI boost replaces the MT3608, and the barrel input gains a resettable fuse. The schematic is the Power sheet (`hardware/kicad/power.kicad_sch`).

## What we need

- Either input runs everything, audio included. On a pedalboard (barrel), no switching regulator should run near the audio except the RP2350's own core regulator.
- Survive a reversed or wrong-voltage adapter.
- Tell firmware which supply is in use (`BARREL_DETECT`).
- Quiet supplies for the codec's analog side.

## Current budget (estimates)

The [3.12" OLED](display.md) and three LEDs raised the 3.3 V load. Nothing here is measured yet.

| Load | Rail | Estimate |
|---|---|---|
| RP2350, flash | 3.3 V | about 50 mA |
| PSRAM | 3.3 V | about 20 mA while active |
| OLED (SSD1322, all pixels lit, current not published) | 3.3 V | up to about 150 mA |
| Codec digital, 3 LEDs, shift registers, pull-ups | 3.3 V | about 25 mA |
| **3.3 V total** | | **about 250 mA worst case** |
| Codec analog (VCC) | 5 V (+5VA) | about 20 mA |
| Op-amps | +V_OPAMP | about 5 mA |
| Bypass relay coils (effect on) | +9V | about 30 to 60 mA, depending on the relay picked |

## Decisions

### 3.3 V: a buck instead of the LDO

- **Why:** an LDO from the 8.6 V rail would burn (8.6 − 3.3) V × 0.25 A ≈ **1.3 W** (calculated) at the worst-case load. In a closed aluminium box that's too hot for a SOT-223, even with copper. The first plan (0.6 W) predates the larger display.
- **U3 TPS563208** (TI SLVSD90B): 4.5 to 17 V in, 3 A synchronous buck, SOT-23-6, LCSC C468250. It's the **forced continuous mode** version: it switches at a fixed 580 kHz at every load, so its ripple never drops into the audio band. The pulse-skipping sibling (TPS563201) would, at light load.
- Values from Table 7-2 for 3.3 V: R61 33.2 kΩ and R62 10 kΩ (3.32 V with the 0.768 V reference), L3 4.7 µH (the top of the 2.2 to 4.7 µH range, for lower ripple current), C62 and C63 22 µF, C64 10 µF and C65 100 nF at the input, C60 100 nF bootstrap, EN pulled up through R60.
- At about 85% efficiency (estimate) the buck draws about 0.11 A from the 9 V rail and wastes about 0.15 W.
- The codec's digital supply still gets FB1 and its own caps, and the OLED keeps FB2 ([OLED supply](oled-supply.md)).

### 5 V analog: LP2985-50, unchanged

- **U2 LP2985-50** (TI SLVS522S) feeds only the PCM3060's VCC (`+5VA`). C38 10 nF on BYPASS gives the datasheet's 30 µVrms noise. C39 is 4.7 µF X7R: the legacy chip needs at least 2.2 µF and accepts ceramic down to 5 mΩ ESR, and the new chip is stable with ceramic. C37 1 µF at the input, ON/OFF tied to the input.

### USB boost: TPS61085 instead of the MT3608

- **Why:** the MT3608 has no manufacturer datasheet, only third-party copies whose ratings disagree by suffix. The TPS61085 is documented by TI, with a design procedure.
- **U4 TPS61085** (TI SLVS859B): 2.3 to 6 V in, 2 A switch, FREQ tied high for 1.2 MHz. L2 3.3 µH (the typical 1.2 MHz value). D3 SS14 rectifier. R39 113 kΩ and R58 18 kΩ set 1.238 V × (1 + 113/18) = 9.0 V. Compensation R59 30 kΩ and C34 1.1 nF, from Table 5 for 9 V out and 5 V in. C35 100 nF soft-start (about 5 ms, calculated from the 10 µA soft-start current). C32 and C33 10 µF at the output.
- FB3 and C36 filter the 1.2 MHz ripple before D4.
- **USB budget (estimate):** about 0.17 A at 9 V is about 1.8 W, so about 0.36 A from USB at 85% efficiency. That's within the 500 mA a USB 2.0 port or USB-C source gives by default.

### Barrel input and protection

- **J3** is a 2-pin JST XH header wired to the panel DC jack. The jack is centre negative, so pin 1 is the sleeve (+9 V) and pin 2 the centre (ground).
- **F1**, a 0.5 A hold PTC resettable fuse, then **D1 SS14** for reverse polarity, which is also the barrel half of the diode-OR.
- **D2 SMAJ13A** TVS on +9V (13 V standoff, 14.4 V minimum breakdown). It conducts below the LP2985's 16 V maximum input, so a wrong 18 V adapter makes D2 conduct and F1 trip instead of damaging the regulators. The TPS563208 is rated to 17 V.
- **C28 47 µF** electrolytic and **C29 10 µF** ceramic on +9V.

### Barrel detect and boost disable

- **D10 BAT54W** feeds a sense node from the barrel side of D1, so a reversed adapter can't pull the detect circuit negative.
- **R34 100 kΩ and R35 47 kΩ** give `BARREL_DETECT` (GPIO15) about 2.8 V at 9 V (calculated). GPIO15 is a fault-tolerant pin: it accepts up to 5.5 V while IOVDD is at 3.3 V, and VIH is 2 V (RP2350 datasheet, 14.8.2.1 and the IO electrical characteristics). Even a 15 V input gives only about 4.6 V.
- **Q3 MMBT3904**, driven through R36 100 kΩ with R37 100 kΩ to ground, pulls the boost's EN low whenever the barrel is present. R38 100 kΩ pulls EN up to VBUS otherwise. TPS61085 EN needs at least 2 V high and at most 0.5 V low (SLVS859B), which Q3 and R38 meet.
- With both inputs connected the boost is off. Its inductor and rectifier still pass about 4.5 V from VBUS, which D4 blocks because +9V is higher.

## Not settled here

- **Relay coil supply.** The first plan used 5 V relays, and nothing generates 5 V for them now (`+5VA` is the codec's). The simplest option is 9 V coil relays straight from +9V (for example Panasonic TQ2-9V, about 15.5 mA per coil, calculated from its 140 mW coil power). This is decided with the Bypass sheet.

## Open items

- Pick the inductors (L2, L3) and the PTC (F1) from parts PCBWay stocks.
- Confirm the SMAJ13A breakdown and clamping voltages against the Littelfuse datasheet.
- On Rev A, measure: OLED current at full white, total 3.3 V current, buck temperature, noise floor on barrel against USB power, and the boost's ripple at the +9V rail.
- PCB layout: follow the layout guidelines in each regulator's datasheet. Keep the boost and buck switch nodes small and away from the codec and op-amps.

## Sources

TI datasheets: [TPS563208 (SLVSD90B)](https://www.ti.com/lit/gpn/tps563208), [TPS61085 (SLVS859B)](https://www.ti.com/lit/gpn/tps61085), [LP2985 (SLVS522S)](https://www.ti.com/lit/gpn/lp2985). [LCSC C468250 (TPS563208DDCR)](https://www.lcsc.com/product-image/C468250.html). RP2350 datasheet, section 14.8.2.1 and the IO electrical characteristics table.
