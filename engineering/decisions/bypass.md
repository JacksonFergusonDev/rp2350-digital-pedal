# Bypass Relays and Jacks

Status: **DECIDED 2026-11-25** for Rev A. This is the circuit behind the [relay true bypass](../analog-front-end.md#4-bypass-relay-true-bypass) plan. The schematic is the Bypass and jacks sheet (`hardware/kicad/bypass.kicad_sch`). Two things changed from the first plan: 9 V relays replace the 5 V ones, and OUT R detects a plug through a stereo jack's ring instead of the tip switch.

## What we need

- True bypass that also works with no power: unpowered relays (NC contacts) pass the guitar straight to both outputs.
- No 5 V rail for relay coils. Since the [power decision](power.md), `+5VA` belongs to the codec alone.
- Firmware must know whether OUT R has a cable, to sum to mono on OUT L when it doesn't.
- One deliberate connection between audio ground and the enclosure.

## Decision

### Relays: Hongfa HFD27/009-S

- **DPDT signal relay, 9 V coil, 405 Ω, 200 mW**, bifurcated gold-plated AgNi contacts (good for low-level audio), DIP 20.2 × 10.2 mm, LCSC C154952 (Hongfa datasheet from LCSC).
- **Coil from +9V** (about 8.6 V after the diode-OR): about 21 mA per coil (calculated), 42 mA for both while the effect is on. The pick-up voltage is at most 6.8 V, so there's margin on both supplies.
- **Timing:** operate 7 ms max, release 4 ms max, well inside the 20 ms window of the [output mute](output-mute.md) sequence.
- **Pinout** (bottom view, verified against the datasheet drawing): coil on pins 1 and 16. Pole A: COM 4, NC 6, NO 8. Pole B: COM 13, NC 11, NO 9. That is the Omron G5V-2's pinout and footprint (pads checked against KiCad's `Relay_DPDT_Omron_G5V-2`), so the schematic uses that symbol and footprint.

| Relay | Pole | COM | NC (bypass) | NO (effect on) |
|---|---|---|---|---|
| K1 | A | `OUT_L_JACK` | `IN_JACK` | `FX_OUT_L` |
| K1 | B | `FX_IN` | GND | `IN_JACK` |
| K2 | A | `OUT_R_JACK` | `IN_JACK` | `FX_OUT_R` |
| K2 | B | spare | spare | spare |

- K1 pole B now **grounds the effect input in bypass** (the first plan left it held only by R1 2.2 MΩ). This keeps the buffer's input quiet and can't affect the bypassed signal.

### Drivers

- **Q1, Q2 MMBT3904**, one per coil, each through its own 4.7 kΩ base resistor (R64, R65) from `RELAY_DRV` (GPIO13). Base current about 0.55 mA for 21 mA of coil current (calculated), a forced gain under 40, so both transistors saturate.
- **D7, D8 1N4148W** flyback diodes across the coils.
- **R66 100 kΩ** holds `RELAY_DRV` low until firmware runs, so the pedal powers up in bypass.

### Jacks: REAN NYS216 stereo for all three

- **REAN NYS216**, 6.35 mm stereo, insulated, PCB mount (Tayda A-7228, 1,020 in stock on 2026-11-25, US$0.70). It's a branded part with a drawing, and using one part for all three jacks keeps the footprints identical. IN and OUT L leave the ring unconnected.
- **Why OUT R detects through the ring:** with a switched mono jack, the switch touches the tip when no plug is in. The tip carries the guitar in bypass, so any detect circuit on that switch would load the pickups or put DC on the signal. With a stereo jack, a mono plug's sleeve shorts the ring to ground. So the ring is the detect contact, and it never touches the audio.
- **Detect circuit:** R67 10 kΩ pulls `OUTR_DETECT` (GPIO14) up to 3.3 V, R68 1 kΩ in series limits ESD current from the ring, and C66 10 nF filters it. A mono plug pulls it to about 0.3 V (calculated), well below the 0.8 V VIL.
- **Limitation:** a stereo (TRS) cable in OUT R leaves the ring floating, so firmware would see "no cable". That's acceptable for a guitar pedal, where outputs use mono cables.

### Chassis bond

- **H1**, a plated M3 mounting hole for a screw or lug to the enclosure, connects to ground through **R63 0 Ω**. It's the only connection between audio ground and the case, because the jacks are insulated. Place it near the input jack. R63 lets you lift the bond on the bench if it causes hum.

## Open items

- Draw the NYS216 footprint from REAN's drawing, and check that its jack centre height suits the PCB height in the [1590DD](enclosure.md).
- Check LCSC stock of the HFD27/009-S again before ordering. PCBWay places the relays as through-hole parts, or they're hand-soldered.
- On Rev A, listen for clicks through the relay changeover with the mute sequence, and check that the bypassed signal is identical with power on and off.

## Sources

Hongfa HFD27 datasheet ([LCSC C154952](https://lcsc.com/product-detail/Power-Relays_HF-Xiamen-Hongfa-Electroacoustic-HFD27-009-S_C154952.html)), [Tayda stereo jack listings](https://www.taydaelectronics.com/catalogsearch/result/?q=stereo+jack+pcb+6.35), KiCad footprint `Relay_THT:Relay_DPDT_Omron_G5V-2`, RP2350 datasheet IO electrical characteristics (VIL).
