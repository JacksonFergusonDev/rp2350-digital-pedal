#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Render the pedal's top panel layout to a to-scale SVG and check that it fits.

Reads hardware/panel/layout.toml, checks spacing and clearances, and writes
hardware/panel/panel-layout.svg. The output depends only on the TOML file, so
the same input always gives the same SVG.

Usage: uv run --directory scripts panel_layout.py [layout.toml] [-o out.svg]
"""

from __future__ import annotations

import argparse
import math
import sys
import tomllib
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

REPO = Path(__file__).resolve().parent.parent
DEFAULT_LAYOUT = REPO / "hardware" / "panel" / "layout.toml"
DEFAULT_SVG = REPO / "hardware" / "panel" / "panel-layout.svg"

INK = "#1d2330"
MUTED = "#6b7280"
LID = "#e7e9ee"
BODY = "#9aa3b2"
KNOB = "#3b4252"
OK = "#1a7f37"
FAIL = "#c62828"


@dataclass(frozen=True)
class Rect:
    """Axis-aligned rectangle given by its centre and size."""

    cx: float
    cy: float
    w: float
    h: float

    @property
    def x0(self) -> float:
        return self.cx - self.w / 2

    @property
    def y0(self) -> float:
        return self.cy - self.h / 2

    @property
    def x1(self) -> float:
        return self.cx + self.w / 2

    @property
    def y1(self) -> float:
        return self.cy + self.h / 2


Shape = Rect | tuple[float, float, float]  # rectangle, or circle (cx, cy, d)


@dataclass(frozen=True)
class Placed:
    """One part placed on the lid."""

    id: str
    part: str
    x: float
    y: float
    spec: dict[str, Any]

    def outline(self) -> Shape | None:
        """What sits above the lid: a knob, cap or bezel, or a display window."""
        if "outline" in self.spec:
            return (self.x, self.y, float(self.spec["outline"]))
        if "window" in self.spec:
            w, h = self.spec["window"]
            return Rect(self.x, self.y, float(w), float(h))
        return None

    def body(self) -> Shape | None:
        """What sits under the lid."""
        if "body" in self.spec:
            w, h = self.spec["body"]
            return Rect(self.x, self.y, float(w), float(h))
        if "body_d" in self.spec:
            return (self.x, self.y, float(self.spec["body_d"]))
        return None


@dataclass(frozen=True)
class WallPlaced:
    """One part placed on the back wall."""

    id: str
    part: str
    x: float
    z: float
    spec: dict[str, Any]


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    detail: str


@dataclass
class Layout:
    data: dict[str, Any]
    parts: list[Placed] = field(default_factory=list)
    wall: list[WallPlaced] = field(default_factory=list)

    @property
    def outer(self) -> tuple[float, float]:
        w, h = self.data["enclosure"]["outer"]
        return float(w), float(h)

    @property
    def inner(self) -> Rect:
        w, h = self.outer
        iw, ih = self.data["enclosure"]["inner"]
        return Rect(w / 2, h / 2, float(iw), float(ih))


def load(path: Path) -> Layout:
    with path.open("rb") as f:
        data = tomllib.load(f)
    layout = Layout(data)
    width, _ = layout.outer
    for row in data.get("row", []):
        spec = data["parts"][row["part"]]
        ids: list[str] = row["ids"]
        pitch = float(row.get("pitch", 0.0))
        centre = float(row.get("x", width / 2))
        start = centre - pitch * (len(ids) - 1) / 2
        for i, pid in enumerate(ids):
            layout.parts.append(Placed(pid, row["part"], start + i * pitch, float(row["y"]), spec))
    for item in data.get("wall", []):
        spec = data["wall_parts"][item["part"]]
        layout.wall.append(WallPlaced(item["id"], item["part"], float(item["x"]), float(item["z"]), spec))
    return layout


def gap(a: Shape, b: Shape) -> float:
    """Clear distance between two shapes; negative when they overlap."""
    if isinstance(a, tuple) and isinstance(b, tuple):
        return math.dist(a[:2], b[:2]) - (a[2] + b[2]) / 2
    if isinstance(a, Rect) and isinstance(b, Rect):
        dx = max(b.x0 - a.x1, a.x0 - b.x1)
        dy = max(b.y0 - a.y1, a.y0 - b.y1)
        if dx < 0 and dy < 0:
            return max(dx, dy)
        return math.hypot(max(dx, 0.0), max(dy, 0.0))
    rect, circ = (a, b) if isinstance(a, Rect) else (b, a)
    assert isinstance(rect, Rect)
    assert isinstance(circ, tuple)
    cx, cy, d = circ
    nx = min(max(cx, rect.x0), rect.x1)
    ny = min(max(cy, rect.y0), rect.y1)
    inside = rect.x0 < cx < rect.x1 and rect.y0 < cy < rect.y1
    dist = math.dist((cx, cy), (nx, ny))
    return -(dist + d / 2) if inside else dist - d / 2


def bounds(s: Shape) -> Rect:
    if isinstance(s, Rect):
        return s
    return Rect(s[0], s[1], s[2], s[2])


def run_checks(layout: Layout) -> list[Check]:
    c = layout.data["checks"]
    checks: list[Check] = []

    worst = math.inf
    pair = ""
    for a, b in combinations(layout.parts, 2):
        oa, ob = a.outline(), b.outline()
        if oa is None or ob is None:
            continue
        g = gap(oa, ob)
        if g < worst:
            worst, pair = g, f"{a.id}/{b.id}"
    need = float(c["min_outline_gap"])
    checks.append(
        Check("Space between knobs, caps and window", worst >= need, f"tightest {worst:.1f} mm ({pair}), need {need:g}")
    )

    worst, pair = math.inf, ""
    for a, b in combinations(layout.parts, 2):
        ba, bb = a.body(), b.body()
        if ba is None or bb is None:
            continue
        g = gap(ba, bb)
        if g < worst:
            worst, pair = g, f"{a.id}/{b.id}"
    checks.append(Check("Under-lid bodies don't collide", worst >= 0, f"tightest {worst:.1f} mm ({pair})"))

    inner = layout.inner
    margin = float(c["body_margin"])
    worst, who = math.inf, ""
    for p in layout.parts:
        for s in (p.body(), p.outline()):
            if s is None:
                continue
            r = bounds(s)
            g = min(r.x0 - inner.x0, inner.x1 - r.x1, r.y0 - inner.y0, inner.y1 - r.y1)
            if g < worst:
                worst, who = g, p.id
    checks.append(
        Check("Everything inside the walls", worst >= margin, f"tightest {worst:.1f} mm ({who}), need {margin:g}")
    )

    need = float(c["foot_clearance"])
    worst, pair = math.inf, ""
    knobs = [p for p in layout.parts if p.part == "encoder"]
    for fs in (p for p in layout.parts if p.part == "footswitch"):
        for k in knobs:
            g = math.dist((fs.x, fs.y), (k.x, k.y)) - float(k.spec["outline"]) / 2
            if g < worst:
                worst, pair = g, f"{fs.id}/{k.id}"
    if math.isfinite(worst):
        checks.append(
            Check(
                "Foot room around the footswitches",
                worst >= need,
                f"{worst:.1f} mm from {pair.split('/')[0]} to the {pair.split('/')[1]} knob, need {need:g}",
            )
        )

    need = float(c["min_plug_gap"])
    worst, pair = math.inf, ""
    for wa, wb in combinations(layout.wall, 2):
        g = abs(wa.x - wb.x) - (float(wa.spec["plug"]) + float(wb.spec["plug"])) / 2
        if g < worst:
            worst, pair = g, f"{wa.id}/{wb.id}"
    if math.isfinite(worst):
        checks.append(
            Check("Plugs fit side by side", worst >= need, f"tightest {worst:.1f} mm ({pair}), need {need:g}")
        )

    width, _ = layout.outer
    worst, who = math.inf, ""
    for w in layout.wall:
        half = float(w.spec["plug"]) / 2
        g = min(w.x - half, width - w.x - half)
        if g < worst:
            worst, who = g, w.id
    if math.isfinite(worst):
        checks.append(Check("Plugs stay within the pedal's width", worst >= 0, f"tightest {worst:.1f} mm ({who})"))
    return checks


def fmt(v: float) -> str:
    """Format a coordinate with no trailing zeros, for stable, compact SVG."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


class Svg:
    def __init__(self) -> None:
        self.items: list[str] = []

    def add(self, tag: str, text: str | None = None, /, **attrs: float | str) -> None:
        parts = []
        for k, v in attrs.items():
            val = fmt(v) if isinstance(v, float | int) else escape(v, {'"': "&quot;"})
            parts.append(f'{k.rstrip("_").replace("_", "-")}="{val}"')
        a = " ".join(parts)
        self.items.append(f"<{tag} {a}/>" if text is None else f"<{tag} {a}>{escape(text)}</{tag}>")

    def rect(self, r: Rect, **attrs: float | str) -> None:
        self.add("rect", x=r.x0, y=r.y0, width=r.w, height=r.h, **attrs)

    def circle(self, x: float, y: float, d: float, **attrs: float | str) -> None:
        self.add("circle", cx=x, cy=y, r=d / 2, **attrs)

    def text(self, x: float, y: float, s: str, size: float = 2.6, **attrs: float | str) -> None:
        attrs.setdefault("fill", INK)
        self.add("text", s, x=x, y=y, font_size=size, **attrs)

    def line(self, x1: float, y1: float, x2: float, y2: float, **attrs: float | str) -> None:
        attrs.setdefault("stroke", MUTED)
        attrs.setdefault("stroke_width", 0.25)
        self.add("line", x1=x1, y1=y1, x2=x2, y2=y2, **attrs)


def draw_screen(svg: Svg, p: Placed, screen: dict[str, Any]) -> None:
    """Draw mock screen content at true size: 1 px = active width / px width.

    The part's spec sets the look: fonts (title, value and label heights in
    pixels), grid (parameter columns and rows), and colours (background, text,
    label, and optional per-parameter accents).
    """
    aw, ah = p.spec["active"]
    px_w, px_h = p.spec["pixels"]
    pitch = float(aw) / float(px_w)
    title_px, value_px, label_px = (float(v) for v in p.spec.get("fonts", [8, 16, 8]))
    cols, rows = p.spec.get("grid", [len(screen["labels"]), 1])
    colours: dict[str, Any] = p.spec.get("colours", {})
    text = str(colours.get("text", "#f3f4f6"))
    muted = str(colours.get("label", "#9ca3af"))
    accents: list[str] = colours.get("accents", [])
    family = str(p.spec.get("font_family", "DejaVu Sans Mono, Menlo, monospace"))

    area = Rect(p.x, p.y, float(aw), float(ah))
    svg.rect(area, fill=str(colours.get("background", "#05070a")))
    band = title_px * 1.5
    if accents:
        svg.add("rect", x=area.x0, y=area.y0, width=area.w, height=band * pitch, fill=accents[0], fill_opacity=0.25)
    svg.text(
        area.x0 + 2 * pitch,
        area.y0 + (band / 2 + title_px * 0.36) * pitch,
        screen["title"],
        size=title_px * pitch,
        fill=text,
        font_family=family,
    )

    labels: list[str] = screen["labels"]
    values: list[str] = screen["values"]
    cell_w = float(px_w) / cols
    cell_h = (float(px_h) - band) / rows
    for i, (label, value) in enumerate(zip(labels, values, strict=True)):
        col, row = i % cols, i // cols
        cx = area.x0 + (col + 0.5) * cell_w * pitch
        top = area.y0 + (band + row * cell_h) * pitch
        if accents:
            accent = accents[i % len(accents)]
            svg.add(
                "rect",
                x=cx - cell_w * 0.3 * pitch,
                y=top + (cell_h - 3) * pitch,
                width=cell_w * 0.6 * pitch,
                height=2 * pitch,
                fill=accent,
            )
            svg.add(
                "rect",
                x=cx - cell_w * 0.45 * pitch,
                y=top + 2 * pitch,
                width=cell_w * 0.9 * pitch,
                height=(cell_h - 4) * pitch,
                fill="none",
                stroke=accent,
                stroke_width=0.5 * pitch,
                rx=3 * pitch,
            )
        svg.text(
            cx,
            top + (cell_h * 0.5 + value_px * 0.3) * pitch,
            value,
            size=value_px * pitch,
            fill=text,
            font_family=family,
            text_anchor="middle",
        )
        svg.text(
            cx,
            top + (cell_h - label_px * 0.6 - (4 if accents else 0)) * pitch,
            label,
            size=label_px * pitch,
            fill=muted,
            font_family=family,
            text_anchor="middle",
        )


def render(layout: Layout, checks: list[Check]) -> str:
    width, height = layout.outer
    enc = layout.data["enclosure"]
    wall_h = float(enc["outside_height"])
    margin = 14.0
    wall_top = -wall_h - 22.0
    notes_x = width + 26.0
    notes_w = 150.0
    view_x, view_y = -margin, wall_top - 16.0
    view_w = notes_x + notes_w + margin - view_x
    view_h = height + 40.0 - view_y

    svg = Svg()
    svg.add("rect", x=view_x, y=view_y, width=view_w, height=view_h, fill="#ffffff")
    svg.text(0, view_y + 8, f"Top panel layout: {enc['name']}, to scale (1 unit = 1 mm)", size=5.0, font_weight="bold")

    # Back wall, unfolded above the lid. Its bottom edge is the lid's top surface.
    wall = Rect(width / 2, wall_top + wall_h / 2, width, wall_h)
    svg.text(
        0,
        wall_top - 2.5,
        "Back wall, unfolded upward (x matches the top view; z measured down from the lid surface)",
        size=2.8,
        fill=MUTED,
    )
    svg.rect(wall, fill=LID, stroke=INK, stroke_width=0.4)
    lid_line = wall_top + wall_h
    for w in layout.wall:
        y = lid_line - w.z
        svg.circle(
            w.x, y, float(w.spec["plug"]), fill="none", stroke=MUTED, stroke_width=0.25, stroke_dasharray="1.2 0.8"
        )
        if "slot" in w.spec:
            sw, sh = w.spec["slot"]
            svg.rect(Rect(w.x, y, float(sw), float(sh)), fill="#ffffff", stroke=INK, stroke_width=0.35, rx=1.5)
        else:
            svg.circle(w.x, y, float(w.spec["hole"]), fill="#ffffff", stroke=INK, stroke_width=0.35)
        svg.text(w.x, wall_top + 4.5, w.id, size=3.0, text_anchor="middle", font_weight="bold")
        svg.text(w.x, lid_line - 2.0, f"x {fmt(w.x)}", size=2.2, fill=MUTED, text_anchor="middle")
    svg.text(width + 2, lid_line - 2, "lid", size=2.4, fill=MUTED)

    # Lid outline, inner wall and under-lid bodies.
    svg.add(
        "rect",
        x=0.0,
        y=0.0,
        width=width,
        height=height,
        rx=float(enc["corner_radius"]),
        fill=LID,
        stroke=INK,
        stroke_width=0.5,
    )
    svg.rect(layout.inner, fill="none", stroke=MUTED, stroke_width=0.25, stroke_dasharray="2 1.2")
    svg.text(layout.inner.x0 + 1.5, layout.inner.y1 - 1.5, "inner wall", size=2.2, fill=MUTED)
    for p in layout.parts:
        b = p.body()
        if isinstance(b, Rect):
            svg.rect(b, fill="none", stroke=BODY, stroke_width=0.3, stroke_dasharray="1.5 1")
        elif b is not None:
            svg.circle(b[0], b[1], b[2], fill="none", stroke=BODY, stroke_width=0.3, stroke_dasharray="1.5 1")

    # Shoe outline for scale.
    shoe = layout.data.get("shoe")
    if shoe:
        fs = next(p for p in layout.parts if p.id == shoe["over"])
        sl = float(shoe["length"])
        toe = float(shoe["ball_to_toe"])
        svg.items.append(
            f'<clipPath id="shoe-clip"><rect x="{fmt(-margin)}" y="-4" width="{fmt(width + 2 * margin)}" height="{fmt(height + 18)}"/></clipPath>'
        )
        svg.add(
            "ellipse",
            cx=fs.x,
            cy=fs.y - toe + sl / 2,
            rx=float(shoe["width"]) / 2,
            ry=sl / 2,
            fill="#b45309",
            fill_opacity=0.06,
            stroke="#b45309",
            stroke_width=0.35,
            stroke_dasharray="3 1.5",
            clip_path="url(#shoe-clip)",
        )
        svg.text(
            fs.x,
            height + 16.5,
            f"shoe sole, about {fmt(float(shoe['width']))} mm wide, ball of the foot on {fs.id}",
            size=2.6,
            fill="#b45309",
            text_anchor="middle",
        )

    # Panel parts.
    for p in layout.parts:
        if "window" in p.spec:
            o = p.outline()
            assert isinstance(o, Rect)
            svg.rect(o, fill="#20242c", stroke=INK, stroke_width=0.35, rx=0.8)
            draw_screen(svg, p, layout.data["screen"])
            body = p.body()
            assert isinstance(body, Rect)
            if body.y1 - o.y1 >= 4.0:  # label the module only where it has room below the window
                svg.text(
                    p.x,
                    body.y1 - 1.6,
                    f"{p.id}: module {fmt(body.w)} x {fmt(body.h)}, active {fmt(p.spec['active'][0])} x {fmt(p.spec['active'][1])}",
                    size=2.3,
                    fill=MUTED,
                    text_anchor="middle",
                )
            continue
        d = float(p.spec["outline"])
        if p.part == "encoder":
            svg.circle(p.x, p.y, d, fill=KNOB, stroke=INK, stroke_width=0.3)
            svg.line(
                p.x, p.y - d / 2 + 1.5, p.x, p.y - d / 4, stroke="#ffffff", stroke_width=0.8, stroke_linecap="round"
            )
            svg.text(p.x, p.y + d / 2 + 3.6, p.id, size=2.8, text_anchor="middle", font_weight="bold")
        elif p.part == "footswitch":
            svg.circle(p.x, p.y, d, fill="#c9cdd6", stroke=INK, stroke_width=0.4)
            svg.circle(p.x, p.y, float(p.spec["hole"]) - 2.0, fill="#eef0f4", stroke=INK, stroke_width=0.3)
            svg.text(p.x + d / 2 + 1.5, p.y + 1.0, p.id, size=2.8, font_weight="bold")
        elif p.part == "led":
            svg.circle(p.x, p.y, d, fill="#d4d7de", stroke=INK, stroke_width=0.3)
            svg.circle(p.x, p.y, 3.0, fill="#e53935")
        else:
            svg.circle(p.x, p.y, d, fill="none", stroke=INK, stroke_width=0.3)
        svg.add("path", d=f"M{fmt(p.x - 1)} {fmt(p.y)}h2M{fmt(p.x)} {fmt(p.y - 1)}v2", stroke=INK, stroke_width=0.12)

    # Row positions and pitches.
    rows: dict[float, list[Placed]] = {}
    for p in layout.parts:
        rows.setdefault(p.y, []).append(p)
    for y, ps in sorted(rows.items()):
        svg.line(-margin + 1, y, -1.5, y, stroke_dasharray="0.8 0.6")
        svg.text(-margin + 1, y - 1.0, f"y {fmt(y)}", size=2.4, fill=MUTED)
        if len(ps) > 1:
            pitch = ps[1].x - ps[0].x
            svg.text(width + 2, y + 1.0, f"pitch {fmt(pitch)}", size=2.4, fill=MUTED)
    svg.line(0, height + 6, width, height + 6, stroke=INK)
    svg.text(width / 2, height + 11, f"{fmt(width)} mm (pedalboard width, landscape)", size=3.0, text_anchor="middle")
    svg.text(width + 2, height - 1.0, f"{fmt(height)} mm deep", size=2.4, fill=MUTED)

    # Notes: checks and legend.
    y = 4.0
    svg.text(notes_x, y, "Checks", size=4.0, font_weight="bold")
    y += 7.0
    for c in checks:
        mark = "PASS" if c.ok else "FAIL"
        svg.text(notes_x, y, f"{mark}  {c.name}", size=2.8, fill=OK if c.ok else FAIL, font_weight="bold")
        svg.text(notes_x + 9.5, y + 3.6, c.detail, size=2.3, fill=MUTED)
        y += 9.5
    y += 4.0
    svg.text(notes_x, y, "Parts", size=4.0, font_weight="bold")
    y += 7.0
    for spec in list(layout.data["parts"].values()) + list(layout.data["wall_parts"].values()):
        svg.text(notes_x, y, spec["label"], size=2.5)
        y += 4.2
    y += 4.0
    svg.text(notes_x, y, "Legend", size=4.0, font_weight="bold")
    legend = [
        "Solid: above the lid (knobs, caps, bezels, window)",
        "Grey dashed: bodies under the lid",
        "Grey dotted on wall: plug body clearance",
        "Screen text drawn at true size (8 and 16 px fonts)",
        "Estimates marked 'verify' in layout.toml",
    ]
    for line in legend:
        y += 4.2
        svg.text(notes_x, y, line, size=2.5, fill=MUTED)

    content = "\n".join(f"  {i}" for i in svg.items)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt(view_w)}mm" height="{fmt(view_h)}mm" '
        f'viewBox="{fmt(view_x)} {fmt(view_y)} {fmt(view_w)} {fmt(view_h)}" '
        'font-family="Helvetica, Arial, sans-serif">\n'
        "  <!-- SPDX-License-Identifier: CERN-OHL-S-2.0 -->\n"
        "  <!-- Generated by scripts/panel_layout.py from hardware/panel/layout.toml. Do not edit. -->\n"
        f"{content}\n</svg>\n"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("layout", nargs="?", type=Path, default=DEFAULT_LAYOUT)
    parser.add_argument("-o", "--output", type=Path, default=DEFAULT_SVG)
    args = parser.parse_args(argv)

    layout = load(args.layout)
    checks = run_checks(layout)
    args.output.write_text(render(layout, checks), encoding="utf-8")
    for c in checks:
        print(f"{'PASS' if c.ok else 'FAIL'}  {c.name}: {c.detail}")
    print(f"wrote {args.output}")
    return 0 if all(c.ok for c in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
