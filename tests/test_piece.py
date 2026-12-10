import json
import os
from pathlib import Path

import pytest

from profilegen.piece import Piece, generate

MODEL_DIR = os.environ.get("MODEL_DIR")
pytestmark = [
    pytest.mark.model,
    pytest.mark.skipif(not MODEL_DIR, reason="MODEL_DIR not set"),
]


def _gen(seed=20261210, K=12):
    return generate(Path(MODEL_DIR), seed=seed, K=K, contributions=47, date="2026-12-10")


def test_generate_deterministic():
    assert _gen().to_json() == _gen().to_json()


def test_generate_covers_theme_length():
    p = _gen()
    end = lambda evs: max(s + d for s, d, _ in evs)  # noqa: E731
    assert end(p.variation) == 192
    assert end(p.theme) == 192


@pytest.mark.parametrize("K", [4, 8, 12, 16])
def test_generate_k_onsets_per_measure(K):
    p = _gen(K=K)
    per_measure = [0] * 12
    for start, _, pitch in p.variation:
        if pitch is not None:
            per_measure[start // p.ticks_per_measure] += 1
    assert per_measure == [K] * 12


def test_different_seeds_differ():
    assert _gen(seed=20261210).variation != _gen(seed=20261211).variation


def test_to_json_round_trip_fields():
    data = json.loads(_gen().to_json())
    assert data["K"] == 12 and data["seed"] == 20261210 and data["tau"] == 1.0 and data["lam"] == 1.0
    assert data["contributions"] == 47 and data["date"] == "2026-12-10"
    assert isinstance(Piece(**data).variation, list)
