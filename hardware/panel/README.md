# Top panel layout

[panel-layout.svg](panel-layout.svg) is a to-scale drawing of the lid and back wall, generated from [layout.toml](layout.toml). Status: **proposed**, for the 1590DD, 6 encoder, 3 footswitch, 3.12" OLED direction. It is not a drill template yet.

[panel-layout-ips.svg](panel-layout-ips.svg), from [layout-ips.toml](layout-ips.toml), is the alternative with a 2.8" 320×240 colour IPS LCD. To make it fit, it uses 18 mm knobs and moves every row further toward the front. The [display decision](../../engineering/decisions/display.md) compares the two.

To change the layout, edit `layout.toml` and regenerate:

```bash
uv run --directory scripts panel_layout.py
```

The script also checks the layout and prints the results, which appear in the drawing too: space between knobs and caps, collisions between bodies under the lid, clearance to the enclosure walls, foot room around each footswitch, and room for plugs on the back wall. It exits with an error if any check fails. A test keeps the committed SVG in step with the TOML.

Dimensions marked "verify" in `layout.toml` are estimates. Confirm them against the part drawings or the delivered parts before the drill template is final.
