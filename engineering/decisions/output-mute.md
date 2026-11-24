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
- **Drive:** each LED through its own 1 kΩ from the `OUT_MUTE` GPIO, about 2 mA. R56 100 kΩ holds `OUT_MUTE` low before firmware runs.
- **Fail-safe:** a normally-open PhotoMOS is off with no power, so an unpowered pedal still passes the guitar through the relays.
- **Sequence:** footswitch press → assert mute and fade the DAC → switch the relays after 10 ms → release the mute at 20 ms → fade in.
- **Pin map change:** GPIO18 moves from spare to `OUT_MUTE`. The expansion header loses EXP_GPIO18, and that header pin becomes ground. See the [MCU decision](mcu.md#gpio-pin-map).

## Options considered

| Option | Verdict |
|---|---|
| **PhotoMOS shunt to ground** | **Chosen.** Silent, isolated drive, no DC injected into the audio, proven in a similar pedal |
| JFET shunt (e.g. J111) | Needs a negative gate voltage to turn off, which a single-supply board doesn't have |
| Firmware fade only | Rejected: can't mute the dry path or a DC step |

## Open items

- Confirm the CPC1017N pinout (pins 1/2 LED anode/cathode, 3/4 switch) against the Littelfuse datasheet, and check LCSC stock (CPC1017NTR) before the PCBWay BOM review.
- Tune the 10 ms and 20 ms timings on Rev A by listening and with a scope.
