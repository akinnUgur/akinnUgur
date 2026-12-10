import xml.etree.ElementTree as ET

from profilegen.piece import Piece
from profilegen.svg import TICK_SECONDS, render_svg

NS = "{http://www.w3.org/2000/svg}"


def _piece():
    return Piece(
        date="2026-12-10", seed=20261210, K=12, tau=1.0, lam=1.0, contributions=47,
        ticks_per_measure=16,
        theme=[[0, 64, 60], [64, 64, 67], [128, 64, 69]],
        variation=[[0, 4, 60], [4, 4, 62], [8, 8, None], [16, 100, 67], [116, 60, 65], [176, 16, 64]],
    )


def _rects(root, cls):
    return [r for r in root.iter(f"{NS}rect") if r.get("class") == cls]


def test_svg_parses_and_counts_notes():
    root = ET.fromstring(render_svg(_piece()))
    assert len(_rects(root, "v")) == 5  # rests are not drawn
    assert len(_rects(root, "t")) == 3


def test_svg_is_self_contained():
    svg = render_svg(_piece())
    assert "<script" not in svg
    assert 'href="http' not in svg
    assert "@import" not in svg


def test_playhead_duration_matches_tempo():
    assert TICK_SECONDS == 0.15
    root = ET.fromstring(render_svg(_piece()))
    durs = {a.get("dur") for a in root.iter(f"{NS}animate")}
    assert "28.8s" in durs


def test_caption_values():
    svg = render_svg(_piece())
    for s in ("K=12", "τ=1.0", "seed 20261210", "47 contributions this week"):
        assert s in svg
