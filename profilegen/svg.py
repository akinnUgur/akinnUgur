"""Animated piano roll of tonight's piece, as one self-contained SVG."""

from __future__ import annotations

from xml.sax.saxutils import escape

from .piece import Piece

TICK_SECONDS = 0.15          # 100 BPM, a sixteenth per tick
W, H = 1000, 320
LEFT, RIGHT, TOP, BOTTOM = 30, 970, 46, 262
BG = "#0d1117"
GRID = "#1c2330"
MUTED = "#8b949e"
DIM, LIT = 0.55, 1.0
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def _fmt(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


def render_svg(piece: Piece) -> str:
    total = piece.total_ticks
    dur = f"{_fmt(total * TICK_SECONDS)}s"
    pitches = [p for _, _, p in piece.theme + piece.variation if p is not None]
    lo, hi = min(pitches) - 1, max(pitches) + 1
    row = (BOTTOM - TOP) / (hi - lo + 1)
    xs = (RIGHT - LEFT) / total

    def x(t: float) -> float:
        return LEFT + t * xs

    def y(p: int) -> float:
        return TOP + (hi - p) * row

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'font-family="{FONT}">',
        '<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" '
        f'x1="{LEFT}" y1="0" x2="{RIGHT}" y2="0">'
        '<stop offset="0" stop-color="#a371f7"/><stop offset="0.5" stop-color="#f778ba"/>'
        '<stop offset="1" stop-color="#39d0d8"/></linearGradient></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>',
        f'<text x="{LEFT}" y="28" fill="{MUTED}" font-size="13" letter-spacing="2">'
        f'TONIGHT\'S VARIATION · THEME: MOZART K. 265 · {escape(piece.date)}</text>',
    ]
    for m in range(0, total + 1, piece.ticks_per_measure):
        out.append(f'<line x1="{_fmt(x(m))}" y1="{TOP}" x2="{_fmt(x(m))}" y2="{BOTTOM}" '
                   f'stroke="{GRID}" stroke-width="1"/>')
    for s, d, p in piece.theme:
        if p is None:
            continue
        out.append(f'<rect class="t" x="{_fmt(x(s))}" y="{_fmt(y(p))}" width="{_fmt(d * xs)}" '
                   f'height="{_fmt(row)}" rx="2" fill="none" stroke="{MUTED}" stroke-opacity="0.35"/>')
    for s, d, p in piece.variation:
        if p is None:
            continue
        k1, k2 = _fmt(s / total), _fmt(min(1.0, (s + d) / total))
        out.append(
            f'<rect class="v" x="{_fmt(x(s) + 0.6)}" y="{_fmt(y(p) + 1)}" width="{_fmt(max(1.0, d * xs - 1.2))}" '
            f'height="{_fmt(row - 2)}" rx="2" fill="url(#g)" opacity="{DIM}">'
            f'<animate attributeName="opacity" values="{DIM};{LIT};{DIM}" keyTimes="0;{k1};{k2}" '
            f'calcMode="discrete" dur="{dur}" repeatCount="indefinite"/></rect>'
        )
    out.append(
        f'<line x1="{LEFT}" y1="{TOP - 4}" x2="{LEFT}" y2="{BOTTOM + 4}" stroke="#f0f6fc" stroke-width="1.5" '
        f'stroke-opacity="0.8">'
        f'<animate attributeName="x1" from="{LEFT}" to="{RIGHT}" dur="{dur}" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="{LEFT}" to="{RIGHT}" dur="{dur}" repeatCount="indefinite"/></line>'
    )
    caption = (f"K={piece.K} · τ={piece.tau} · seed {piece.seed} · "
               f"{piece.contributions} contributions this week")
    out.append(f'<text x="{LEFT}" y="296" fill="{MUTED}" font-size="14">{escape(caption)}</text>')
    out.append(f'<text x="{RIGHT}" y="296" fill="{MUTED}" font-size="14" text-anchor="end" '
               f'fill-opacity="0.7">exact sampling · diminution model</text>')
    out.append("</svg>")
    return "\n".join(out)
