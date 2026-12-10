# RP2350 digital pedal engineering

This directory holds contributor references and the evidence behind design decisions. See [PROGRESS.md](../PROGRESS.md) for where the project stands and what's next.

## Maintained references

- [Analog front end](analog-front-end.md) covers power (9 V barrel and USB-C), the input buffer, the stereo output stage, relay bypass, controls, the noise budget and layout rules.

- [Reference projects and lessons learned](reference-projects.md): open RP2350, Daisy Seed and other pedal projects, their licenses, and the mistakes they made that we should avoid.

## Hardware design files

- [KiCad project](../hardware/kicad/README.md): schematic sheets, conventions and review status.

## Decisions

- [Project direction](decisions/direction.md): firmware, language, UI, enclosure, sourcing, and putting the RP2350A directly on the PCB.
- [Audio codec](decisions/codec.md): why the TI PCM3060, its hardware-mode configuration and the clocking scheme.
- [Power circuit](decisions/power.md): barrel protection, USB boost, a 3.3 V buck in forced continuous mode, the codec's 5 V LDO, and the barrel detect.
- [Bypass relays and jacks](decisions/bypass.md): 9 V HFD27 relays, the contact map, coil drivers, OUT R plug detect through the jack's ring, and the single chassis bond.
- [Output filter](decisions/output-filter.md): TI's 2-pole low-pass after the DAC, against the PCM3060's out-of-band noise.
- [Output mute](decisions/output-mute.md): PhotoMOS switches that ground the outputs while the bypass relays switch.
- [OLED supply](decisions/oled-supply.md): a ferrite-filtered 3.3 V rail for the display.
- [BOOTSEL access](decisions/bootsel-access.md): entering BOOTSEL through the encoder button with the enclosure closed.
- [PCB stackup](decisions/pcb-stackup.md): 4 layers with a solid ground plane.
- [Op-amp](decisions/op-amp.md): why the TL072H instead of the classic TL072 (input range on a single 8.7 V rail), with the corrected noise budget.
- [RP2354A](decisions/rp2354.md): the RP2354A's 2 MB in-package flash instead of an external 16 MB chip, with the old footprint kept as a fallback.
- [MCU circuit and pin map](decisions/mcu.md): the RP2350A core copied from Raspberry Pi's minimal design, the PSRAM and USB additions, and the GPIO assignment (an invariant).
- [Enclosure](decisions/enclosure.md): a Hammond 1590DD, landscape, with every jack on the back edge.
- [Controls](decisions/controls.md): six endless encoders with push switches, read with the footswitches through a 74HC165 chain scanned by PIO, plus an expression and aux jack on two ADC pins.
- [Footswitches](decisions/footswitches.md): three soft-touch switches (bypass, tap, preset) with an LED above each.
- [Display](decisions/display.md): a 3.12" 256×64 SSD1322 OLED on SPI, compared with smaller OLEDs and colour IPS LCDs.
- [Panel parts](decisions/panel-parts.md) (proposed): Tayda shortlist for encoders, OLED, footswitches, jacks, DC jack, LEDs, bezels and knobs, and the case for PCB-mounting most of them.
- [GuitarPedalSTM32 review](decisions/guitarpedalstm32-review.md): what we changed after comparing GuitarML's pedal with ours (test points, codec I2C option, electrolytic coupling caps, a placement check), and the deferred findings with the step where each is due.
- [Prototype strategy](decisions/prototype-strategy.md): skipping the full breadboard for a debug-friendly Rev A PCB, and what would trigger a Rev B.
