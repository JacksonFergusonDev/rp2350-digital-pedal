<!-- rumdl-disable MD033 MD041 -->
<div align="center">

# RP2350 Digital Pedal

**An open-hardware stereo multi-effects guitar pedal built around the Raspberry Pi RP2350.**

![Status](https://img.shields.io/badge/status-planning-f97316?style=flat-square&labelColor=0f172a) [![CI](https://img.shields.io/github/actions/workflow/status/JacksonFergusonDev/rp2350-digital-pedal/ci.yml?branch=main&style=flat-square&labelColor=0f172a)](https://github.com/JacksonFergusonDev/rp2350-digital-pedal/actions/workflows/ci.yml) ![MCU](https://img.shields.io/badge/MCU-RP2350-f97316?style=flat-square&labelColor=0f172a&logo=raspberrypi&logoColor=white) ![Firmware](https://img.shields.io/badge/firmware-C%2B%2B-f97316?style=flat-square&labelColor=0f172a&logo=cplusplus&logoColor=white) [![License](https://img.shields.io/badge/license-GPLv3%20%2F%20CERN--OHL--S-f97316?style=flat-square&labelColor=0f172a)](#license)

| [Overview](#overview) | [Hardware](#hardware) | [Engineering notes](engineering/README.md) | [Development](#development) |

</div>
<!-- rumdl-enable MD033 MD041 -->

## Overview

A digital guitar pedal with its own firmware, a 24-bit audio codec and a small screen for choosing effects and presets. It follows [Systems Audio Lab](https://github.com/JacksonFergusonDev/systems-audio-lab), which built an analog overdrive and the instruments to measure it. This project moves the effects into software.

The project is in the design stage: the main decisions are made and the Rev A schematic is being drawn. See [PROGRESS.md](PROGRESS.md) for where things stand.

## Hardware

- **MCU:** Raspberry Pi RP2354A (an RP2350A with 2 MB flash in the package; dual Cortex-M33, 150 MHz) placed directly on the PCB, with 8 MB PSRAM for long delays and loopers.
- **Audio:** TI PCM3060 24-bit codec at 48 kHz, mono input and stereo output, about 99 dB dynamic range (datasheet figure, not yet measured).
- **Controls:** 128×64 OLED, rotary encoder, 4 pots, 2 soft-touch footswitches, clip LED.
- **Bypass:** relay true bypass that passes your guitar through when the pedal has no power.
- **Power:** standard 9 V barrel jack or USB-C, which also carries firmware updates and the preset editor.
- **Enclosure:** Hammond 1590DD, drilled and UV-printed by Tayda.

The [engineering notes](engineering/README.md) explain each decision.

## Development

Install [prek](https://github.com/j178/prek) and [just](https://github.com/casey/just), then install the Git hooks:

```bash
prek install
```

`just` lists the available commands. Firmware build instructions arrive with the firmware.

## License

This is open source hardware and software, and it stays open: anyone may use, study, modify, build and sell it, and anyone who distributes a modified version must share their changes under the same terms.

| Part | License |
|---|---|
| Firmware, scripts and other code | [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt) |
| Hardware design files (schematics, PCB layout, enclosure drawings) | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Documentation, engineering notes and photos | [CC-BY-SA-4.0](LICENSES/CC-BY-SA-4.0.txt) |

Source location for the hardware design, as CERN-OHL-S-2.0 asks: <https://github.com/JacksonFergusonDev/rp2350-digital-pedal>

## Acknowledgements

PCB fabrication and assembly are sponsored by [PCBWay](https://www.pcbway.com).
