# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path

import pytest

import panel_layout as pl

PANEL = pl.REPO / "hardware" / "panel"


@pytest.mark.parametrize(
    ("layout", "svg"),
    [("layout.toml", "panel-layout.svg"), ("layout-ips.toml", "panel-layout-ips.svg")],
)
def test_committed_layout_passes_and_svg_is_current(tmp_path: Path, layout: str, svg: str) -> None:
    out = tmp_path / "panel.svg"
    assert pl.main([str(PANEL / layout), "-o", str(out)]) == 0
    assert out.read_text(encoding="utf-8") == (PANEL / svg).read_text(encoding="utf-8"), (
        f"{svg} is stale: regenerate it from {layout} with scripts/panel_layout.py"
    )


def test_crowded_knobs_fail(tmp_path: Path) -> None:
    text = pl.DEFAULT_LAYOUT.read_text(encoding="utf-8").replace("pitch = 28.0", "pitch = 21.0")
    layout = tmp_path / "layout.toml"
    layout.write_text(text, encoding="utf-8")
    checks = {c.name: c for c in pl.run_checks(pl.load(layout))}
    assert not checks["Space between knobs, caps and window"].ok


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ((0.0, 0.0, 10.0), (20.0, 0.0, 10.0), 10.0),
        (pl.Rect(0, 0, 10, 10), pl.Rect(20, 0, 10, 10), 10.0),
        (pl.Rect(0, 0, 10, 10), (15.0, 0.0, 4.0), 8.0),
        ((0.0, 0.0, 10.0), (4.0, 0.0, 10.0), -6.0),
    ],
)
def test_gap(a: pl.Shape, b: pl.Shape, expected: float) -> None:
    assert pl.gap(a, b) == pytest.approx(expected)
