# BOOTSEL From Outside the Enclosure

Status: **DECIDED 2026-11-24.** Holding the encoder button while powering up puts the RP2350 into BOOTSEL (USB drive) mode.

## What we need

A way to flash firmware with the pedal closed. Normally the RP2350 boots from the firmware in flash, so USB updates usually work. A bad firmware, though, can leave nothing listening on USB. The BOOTSEL button (SW1) is on the PCB inside the enclosure.

## Evidence

Torvalds found his BOOTSEL button "useless the moment the thing is screwed into a box". He wired BOOTSEL to the encoder's push switch through a Schottky diode, and added a MIDI command that reboots into BOOTSEL. Source in the [reference projects](../reference-projects.md#rp2350-hardware-and-firmware).

## Decision

- **D9 (BAT54W Schottky)**: anode on `USB_BOOT_N` (the BOOTSEL button node, which reaches QSPI_SS through R43 1 kΩ), cathode on `ENC_SW`.
- **Pressing the encoder** pulls `USB_BOOT_N` to about 0.3 V through D9. The bootrom reads QSPI_SS low at power-up and starts in BOOTSEL. During normal running this is the same as pressing SW1: R43 lets the RP2350 over-drive the pull-down, as in Raspberry Pi's reference design.
- **Flash traffic can't fake a press:** when QSPI_SS goes low during flash access, D9 is reverse biased against the `ENC_SW` pull-up, so the encoder GPIO doesn't see it.
- **R57 10 kΩ** pulls `ENC_SW` up externally. That keeps the diode biased and avoids relying on the internal pull-up (see erratum RP2350-E9 in the [MCU decision](mcu.md)).
- SW1 and SW2 stay on the board for bench work.
- **Firmware:** add a menu item and a USB command that call the bootrom's reset-to-USB-boot function, so updates normally need no button at all.

## Open items

- Check on Rev A that holding the encoder at power-up reliably enters BOOTSEL, and that encoder presses never disturb flash reads while running.
