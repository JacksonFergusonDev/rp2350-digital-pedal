# Panel Parts

Status: **PROPOSED 2026-11-24.** This is a shortlist from Tayda's catalogue (prices and stock checked 2026-11-24, Tayda prices are US$). It becomes a decision when you pick from it. The Bypass and jacks and the Controls and UI sheets wait for these choices, and the PCB layout and drill template depend on them.

## What we need

- Fit in a Hammond 1590BB-size enclosure: 4 pots, an encoder, an OLED behind a rectangular window, 2 footswitches, 2 LEDs, 3 audio jacks and a DC jack.
- Electrical constraints already fixed by the schematic:
  - **OLED on I2C** (the [pin map](mcu.md#gpio-pin-map) gives it 2 pins, GPIO2 and GPIO3).
  - **OUT R needs a switched jack** so firmware can detect a cable (`OUTR_DETECT`).
  - **LEDs are driven straight from 3.3 V GPIOs**, so their forward voltage must leave room for a current-limiting resistor.
  - **Footswitches are momentary SPST**: they only signal the RP2350, and the relays switch the audio.
- Parts PCBWay doesn't place (Tayda parts are hand-soldered), with branded parts preferred where Tayda has them, because they come with real datasheets.

## Mounting: PCB-mount most panel parts (recommended)

| Approach | For | Against |
|---|---|---|
| **PCB-mount pots, encoder and jacks; wire the footswitches and DC jack (recommended)** | Few wires. The drill template comes from the same layout as the PCB, so holes line up by design. Standard practice for dense 1590BB pedals | Every PCB-mounted part's height must line up under the lid, so part choice and board height are linked |
| Wire everything to the panel | Any part works, and parts can move freely | About 30 wires to route and solder by hand, more hum pickup, and drilling drawn separately from the board |

Footswitches stay wired because they sit in the lower third of the lid, below the main board, and their bodies are too deep to share space with it. The OLED module sits on a header plus standoffs, so its glass lands just under the window.

## Shortlist

| Part | Recommended (Tayda SKU) | Alternatives | Notes |
|---|---|---|---|
| **Pots ×4** | **Alpha RV16AF-41-15R1-B10K** (A-2969): 16 mm, B10K linear, PCB mount, 6.35 mm round shaft, 15 mm long, 8,747 in stock, US$0.59 | RV16AF-41-15R-B10K (A-1624): same with a 6 mm round shaft, 4,444 in stock | Alpha publishes drawings. Dust seals are sold separately. Pick the shaft to suit the knobs |
| **Encoder** | **Alpha RE111F-41B3-15F-20P** (A-6331): 11 mm, 20 detents, push switch, PCB mount ("vertical"), 6 mm D shaft, 726 in stock, US$1.59 | RE111F-21B3 (A-6329), the non-"vertical" version with a switch: out of stock | The "-41" mounting code matches the pots'. Confirm from Alpha's drawing that both mean the shaft is perpendicular to the board |
| **OLED** | **0.96" 128×64 I2C module, 4 pins** (A-7007 blue, 3,988,885 in stock; or A-7058 white, 106 in stock), US$1.59 | 2.42" OLED (A-7502): larger and easier to read, but out of stock until 2026-12-03, and these usually ship wired for SPI. A 1.3" 128×64 I2C module (usually SH1106 controller) from another supplier | Tayda doesn't name the controller. 4-pin 0.96" modules are almost always SSD1306, which firmware will confirm. Module size 25.2 × 26.2 × 4.3 mm. Check the header pin order (VCC/GND vary between batches) on the delivered part before layout. The 0.91" modules are only 128×32, too small |
| **Footswitches ×2** | **PIC PBS24B4** (A-1091): SPST momentary, soft touch (silent), 1,867 in stock, US$1.97 | Daier PBS-24B-2 OFF-(ON) (A-4807), 1,290 in stock. Tayda SF13N3 soft touch, 4 pins (A-7905). Tayda's spring actuator that presses a tactile switch on the PCB (A-8660, 47 in stock) | Soft touch means no click, which suits relay bypass. The spring-actuator option removes the wiring but needs the PCB to reach under the footswitch, so it's a layout choice |
| **Audio jacks ×3** | **Tayda PJ-644C mono, switched, insulated, PCB pins** (A-6041), 5,144 in stock, US$0.49 | Lumberg KLBM 3 (A-3577), panel mount, US$2.08. Neutrik NYS2152G (A-6756), PCB, out of stock | One part for IN, OUT L and OUT R. The switch on OUT R gives `OUTR_DETECT`. Insulated jacks keep the audio ground off the enclosure, so we choose where ground meets the case. Download the datasheet from the product page to check the footprint |
| **DC jack** | **2.1 mm enclosed frame with switch, panel mount** (A-2237), 20,691 in stock, US$0.13 | Same jack with a threaded nut (A-6729). Lumberg NEB/J 21 C (A-1167), US$1.99 | The standard pedal DC jack, center negative when wired that way. Its switch lug changes state when a plug is inserted, so it can provide `BARREL_DETECT` instead of a divider on the Power sheet |
| **LEDs ×2** | **3 mm red** (A-261) for clip. **3 mm bi-colour red/green** (A-1076, Vf 2.0 to 2.2 V) or a plain green or yellow for effect-on | Amber (A-6499), flat-top red (A-8041) | Avoid blue and white: Vf is about 3 V, too close to the 3.3 V GPIO. They would need a transistor driver from the 9 V rail |
| **LED bezels** | **3 mm chrome metal bezel** (A-661, LH3) with its plastic insert (A-7116) | 3 mm plastic bezel (A-772), plastic clip (A-774) | Choose for looks. The LED legs must reach the PCB if the LEDs are board-mounted |
| **Knobs** | Your choice | | Must match the pot shaft (6.35 mm or 6 mm round, set screw) and the encoder's 6 mm D shaft. Knob diameter sets the minimum pot spacing: four knobs across the 1590BB's roughly 94 mm width allows about 20 mm knobs |

## Open items

- Pick from the shortlist: OLED size and colour, LED colours, bezel style, pot shaft diameter and knobs.
- Confirm the Alpha "-41" mounting style for the pots and encoder from Alpha's drawings, and the PJ-644C footprint from Tayda's datasheet.
- Once you pick, measure the delivered OLED module (header pin order, mounting holes, glass offset) before PCB placement.
- Then set the board height: pot and encoder bushing length, OLED standoff height and jack centre height all have to match the 1590BB's internal depth.
