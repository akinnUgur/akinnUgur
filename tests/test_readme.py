import datetime as dt

import pytest

from profilegen.piece import Piece
from profilegen.readme import CAPTION, CLIENT_PROJECTS, replace_block, uptime_block, uptime_months, variation_block

DOC = "intro\n<!-- x:start -->\nold\n<!-- x:end -->\noutro\n"


def test_replace_block_keeps_outside_text():
    out = replace_block(DOC, "x", "new")
    assert out == "intro\n<!-- x:start -->\nnew\n<!-- x:end -->\noutro\n"


def test_replace_block_idempotent():
    once = replace_block(DOC, "x", "new")
    assert replace_block(once, "x", "new") == once


def test_replace_block_missing_marker():
    with pytest.raises(ValueError):
        replace_block("no markers here", "x", "new")


def test_replace_block_duplicated_marker():
    with pytest.raises(ValueError):
        replace_block(DOC + DOC, "x", "new")


def test_uptime_months():
    assert uptime_months(dt.date(2026, 12, 10)) == 23
    assert uptime_months(dt.date(2025, 1, 31)) == 0


def test_uptime_block_shows_months():
    assert "Up 23 months (healthy)" in uptime_block(23)
    assert uptime_block(23).startswith("```")


def test_uptime_block_shows_client_projects():
    block = uptime_block(23)
    assert f"{CLIENT_PROJECTS}/{CLIENT_PROJECTS} healthy" in block
    assert "99% uptime each" in block


def test_variation_block():
    p = Piece(date="2026-12-10", seed=20261210, K=12, tau=1.0, lam=1.0, contributions=47,
              ticks_per_measure=16, theme=[[0, 16, 60]], variation=[[0, 16, 60]])
    block = variation_block(p)
    assert "variation.svg?v=20261210" in block
    assert CAPTION == "Mozart wrote 12 variations on this theme. My GitHub writes one every night."
    assert CAPTION in block
