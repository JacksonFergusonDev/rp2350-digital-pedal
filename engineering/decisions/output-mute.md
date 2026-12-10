# Output Mute During Bypass Switching

Status: **DECIDED 2026-11-24.** Two PhotoMOS switches short the output jacks to ground while the bypass relays change over.

## What we need

Switching between bypass and effect must not pop or click. The first pass relied on fading the DAC output in firmware, which only silences the effect path.

## Why a fade isn't enough

- While the relay contacts move, the output jack briefly sees neither path, or both. A DC difference between the dry path and the effect path's coupling capacitor turns into a step.
- In bypass, the dry guitar signal goes straight through the relay, so firmware can't fade it.
- Two open projects solve this with a hardware mute (see the [reference projects](../reference-projects.md#bypass)):
  - **bkshepherd/DaisySeedProjects:** CPC1017N/CPC1018N PhotoMOS switches shorting the output to ground. Firmware mutes, toggles the relay after 10 ms, and unmutes at 20 ms.
  - **mstratman/relay-bypass:** a 35 ms optocoupler mute.

## Decision

- **U11 and U12: CPC1017N PhotoMOS** (1-Form-A, normally open), one per output. The switch side shorts `OUT_L_JACK` or `OUT_R_JACK` (the relay commons that feed the jacks, drawn on the Bypass sheet) to ground. The dry and effect paths are both muted, whichever the relay is passing.
- **Drive:** each LED through its own 470 Ω (R54, R55) from the `OUT_MUTE` GPIO, about 4 mA each with the GPIO set to 12 mA drive strength. The datasheet specifies the switching times at 5 mA, and the LED needs at most 1 mA to turn on (DS-CPC1017N-R10, page 2). R56 100 kΩ holds `OUT_MUTE` low before firmware runs.
- **Fail-safe:** a normally-open PhotoMOS is off with no power, so an unpowered pedal still passes the guitar through the relays.
- **Sequence:** footswitch press → assert mute and fade the DAC → switch the relays 20 ms later → release the mute 20 ms after that → fade in. The PhotoMOS takes up to 10 ms to turn on and up to 10 ms to turn off (DS-CPC1017N-R10, page 2), so bkshepherd's 10 ms steps would be too tight for this part.
- **Mute depth (calculated):** 16 Ω on-resistance against the 1 kΩ output resistor R10 gives about 36 dB on the effect path, on top of the digital fade. The dry path comes from a pickup with kilohms of source impedance, so it drops by 50 dB or more.
- **Pin map change:** GPIO18 moves from spare to `OUT_MUTE`. The expansion header loses EXP_GPIO18, and that header pin becomes ground. See the [MCU decision](mcu.md#gpio-pin-map).

## Options considered

| Option | Verdict |
|---|---|
| **PhotoMOS shunt to ground** | **Chosen.** Silent, isolated drive, no DC injected into the audio, proven in a similar pedal |
| JFET shunt (e.g. J111) | Needs a negative gate voltage to turn off, which a single-supply board doesn't have |
| Firmware fade only | Rejected: can't mute the dry path or a DC step |

## Verified

- **Pinout** (DS-CPC1017N-R10, page 1): pin 1 +Control (LED anode), pin 2 −Control (LED cathode), pins 3 and 4 Load. This matches the schematic.
- **Stock:** LCSC C81521 (CPC1017NTR, reel), 16,407 in stock on 2026-11-24 at US$1.60 each in single quantities.

## Open items

- Tune the 20 ms timings on Rev A by listening and with a scope.
- Consider the CPC1018N (same package) for a deeper mute, once its on-resistance, LED current and switching time are checked in the datasheet. See the [GuitarPedalSTM32 review](guitarpedalstm32-review.md#part-swaps-before-the-bom-is-final-step-7).
