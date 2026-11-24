# RP2350 digital pedal engineering

This directory holds contributor references and the evidence behind design decisions. See [PROGRESS.md](../PROGRESS.md) for where the project stands and what's next.

## Maintained references

- [Analog front end](analog-front-end.md) covers power (9 V barrel and USB-C), the input buffer, the stereo output stage, relay bypass, controls, the noise budget and layout rules.

## Hardware design files

- [KiCad project](../hardware/kicad/README.md): schematic sheets, conventions and review status.

## Decisions

- [Project direction](decisions/direction.md): firmware, language, UI, enclosure, sourcing, and putting the RP2350A directly on the PCB.
- [Audio codec](decisions/codec.md): why the TI PCM3060, its hardware-mode configuration and the clocking scheme.
