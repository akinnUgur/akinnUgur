"""Tonight's piece: a variation of the K. 265 theme from the diminution model."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

TAU = 1.0
LAM = 1.0

Event = tuple  # (start_tick, dur_ticks, midi_pitch or None for a rest)


@dataclass
class Piece:
    date: str
    seed: int
    K: int
    tau: float
    lam: float
    contributions: int
    ticks_per_measure: int
    theme: list
    variation: list

    def to_json(self) -> str:
        return json.dumps(asdict(self), separators=(",", ":"))

    @property
    def total_ticks(self) -> int:
        return max(s + d for s, d, _ in self.variation)


def generate(model_dir: Path, seed: int, K: int, contributions: int, date: str) -> Piece:
    """Sample one variation exactly from the model checked out at `model_dir` (read-only)."""
    model_dir = str(Path(model_dir).resolve())
    if not (Path(model_dir) / "src" / "event").is_dir():
        raise RuntimeError(f"no diminution model checkout at {model_dir}")
    if model_dir not in sys.path:
        sys.path.insert(0, model_dir)
    from src.event.model import EventConfig, EventProblem
    from src.event.sampling import sample_exact
    from src.event.tables import EventTables
    from src.render import melody_events, theme_events
    from src.showcase import twinkle

    theme = twinkle()
    prob = EventProblem(theme, EventTables.load(), EventConfig(K=K, lam=LAM))
    sol = sample_exact(prob, tau=TAU, n=1, seed=seed)[0]
    if not sol.feasible:
        raise RuntimeError(f"model found no feasible variation for K={K}")
    variation = [list(e) for e in melody_events(prob.decode(sol.states))]
    return Piece(
        date=date, seed=seed, K=K, tau=TAU, lam=LAM, contributions=contributions,
        ticks_per_measure=theme.T // theme.n_measures,
        theme=[list(e) for e in theme_events(theme)],
        variation=variation,
    )
