# Panel Parts

Status: **PROPOSED 2026-11-24, updated 2026-11-25.** This is a shortlist from Tayda's catalogue (Tayda prices are US$; stock checked 2026-11-24 unless noted). The enclosure, controls, footswitches and display are now decided (see [enclosure](enclosure.md), [controls](controls.md), [footswitches](footswitches.md) and [display](display.md)). Knobs, LED colours and bezels are still to pick.

## What we need

- Fit a [Hammond 1590DD](enclosure.md) lid, laid out in the [panel drawing](../../hardware/panel/README.md): 6 encoders, the 3.12" OLED behind a rectangular window, 3 footswitches and 3 LEDs, plus 3 audio jacks, a DC jack and USB-C on the back edge.
- Electrical constraints already fixed by the schematic:
  - **OLED on SPI** (5 pins, see the [pin map](mcu.md#gpio-pin-map)).
  - **OUT R needs a switched jack** so firmware can detect a cable (`OUTR_DETECT`).
  - **LEDs are driven straight from 3.3 V GPIOs**, so their forward voltage must leave room for a current-limiting resistor.
  - **Footswitches are momentary SPST**: they only signal the RP2350, and the relays switch the audio.
- Parts PCBWay doesn't place (Tayda parts are hand-soldered), with branded parts preferred where Tayda has them, because they come with real datasheets.

## Mounting: PCB-mount most panel parts (recommended)

| Approach | For | Against |
|---|---|---|
| **PCB-mount the encoders and jacks; wire the footswitches, DC jack and OLED (recommended)** | Few wires. The drill template comes from the same layout as the PCB, so holes line up by design | Every PCB-mounted part's height must line up under the lid, so part choice and board height are linked |
| Wire everything to the panel | Any part works, and parts can move freely | Over 40 wires to route and solder by hand, more hum pickup, and drilling drawn separately from the board |

Footswitches stay wired because they sit near the front edge, and their bodies are too deep to share space with the board.

**Decided 2026-11-26: one main board.** The encoders and jacks mount on a single PCB, which is cheaper and needs no board-to-board connector. The catch is that the encoder bushing length and the jack centre height both depend on the board's height under the lid. If the drawings or the delivered parts show those two heights can't both work, split into a control board under the lid and a main board below.

**The OLED mounts to the lid, not the PCB.** Tayda gives only the module's outline (100 × 33.5 × 6.3 mm), with no drawing of its mounting holes, header position or where the active area sits on the glass. So the module is fixed under the lid window (standoffs bonded to the lid, or foam tape) and aligned to the window by eye at assembly, then plugs into the main PCB by a cable. The PCB only needs a keep-out for the module and a connector, so the board can be laid out before the module arrives. The same mounting suits the Newhaven fallback.

## Shortlist

| Part | Recommended (Tayda SKU) | Alternatives | Notes |
|---|---|---|---|
| **Encoders ×6** | **Alpha RE111F-41B3-15F-20P** (A-6331): 11 mm, 20 detents, push switch, PCB mount ("vertical"), 6 mm D shaft, 726 in stock, US$1.59 | RE111F-21B3 (A-6329), the non-"vertical" version with a switch: out of stock | Confirm from Alpha's drawing that "-41" means the shaft is perpendicular to the board |
| **OLED** | **3.12" 256×64 white OLED, SSD1322** (A-8537): SPI, 100 × 33.5 mm, US$13.99, 3 in stock on 2026-11-25 | Newhaven NHD-3.12-25664UC series (same controller and active area, about US$42 to 46) | Decided: see the [display decision](display.md). Buy 2 while stock lasts |
| **Footswitches ×3** | **PIC PBS24B4** (A-1091): SPST momentary, soft touch (silent), 1,867 in stock, US$1.97 | Daier PBS-24B-2 OFF-(ON) (A-4807), 1,290 in stock. Tayda SF13N3 soft touch, 4 pins (A-7905) | Soft touch means no click, which suits relay bypass |
| **Audio jacks ×3, plus the expression jack** | **REAN NYS216 stereo, insulated, PCB** (A-7228), 1,020 in stock on 2026-11-25, US$0.70 | Tayda PJ-644C mono switched (A-6041), US$0.49, the first pick | Decided in the [bypass decision](bypass.md): one branded part for IN, OUT L and OUT R. OUT R's ring detects a mono plug, which a switched mono jack can't do without touching the bypassed guitar signal. Insulated jacks keep the audio ground off the enclosure; H1 is the single chassis bond |
| **DC jack** | **2.1 mm enclosed frame with switch, panel mount** (A-2237), 20,691 in stock, US$0.13 | Same jack with a threaded nut (A-6729). Lumberg NEB/J 21 C (A-1167), US$1.99 | The standard pedal DC jack, centre negative when wired that way. Its switch lug can provide `BARREL_DETECT` instead of a divider on the Power sheet |
| **LEDs ×3** | **3 mm** green, yellow or red, one above each footswitch. Bi-colour red/green (A-1076, Vf 2.0 to 2.2 V) would need a second pin each | Amber (A-6499), flat-top red (A-8041) | Avoid blue and white: Vf is about 3 V, too close to the 3.3 V GPIO. Clipping now shows on the OLED, so there's no clip LED |
| **LED bezels** | **3 mm chrome metal bezel** (A-661, LH3) with its plastic insert (A-7116) | 3 mm plastic bezel (A-772), plastic clip (A-774) | Choose for looks. The LEDs are board-mounted (D12 to D14 on the Controls sheet), so their legs must reach from the PCB to the bezel |
| **Knobs ×6** | Your choice | | Must fit the encoder's 6 mm D shaft. The layout assumes 20 mm knobs at 28 mm pitch, leaving 8 mm between them; anything up to about 24 mm fits |

## Open items

- Pick knobs, LED colours and bezel style.
- Confirm the Alpha "-41" mounting style from Alpha's drawing, and draw the NYS216 footprint from REAN's drawing.
- Check the delivered OLED module's header pin order against the SSD1322 7-pin SPI convention before wiring its cable.
- Then set the board height: encoder bushing length, OLED standoff height and jack centre height all have to match the 1590DD's 33 mm body depth.
