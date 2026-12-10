"""Rewriting the generated blocks of README.md."""

from __future__ import annotations

import datetime as dt
import re

from .piece import Piece

PAGES = "https://akinnugur.github.io/akinnUgur/"
PAPER = "https://github.com/akinnUgur/diminution-optimization/blob/main/paper/main.pdf"
CAPTION = "Mozart wrote 12 variations on this theme. My GitHub writes one every night."
BAKSOFT_SINCE = dt.date(2025, 1, 1)
CLIENT_PROJECTS = 12          # client systems in production; edit by hand


def replace_block(text: str, name: str, content: str) -> str:
    """Replace what lies between <!-- name:start --> and <!-- name:end --> (each exactly once)."""
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
        raise ValueError(f"README needs exactly one {start} ... {end} pair")
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    return pattern.sub(lambda _: f"{start}\n{content}\n{end}", text)


def uptime_months(today: dt.date, since: dt.date = BAKSOFT_SINCE) -> int:
    months = (today.year - since.year) * 12 + (today.month - since.month)
    return months - (today.day < since.day)


def variation_block(piece: Piece) -> str:
    v = piece.date.replace("-", "")
    return (
        f'<a href="{PAGES}"><img src="{PAGES}variation.svg?v={v}" width="100%" '
        f'alt="Tonight\'s variation of the K. 265 theme (K={piece.K}, seed {piece.seed})"></a>\n\n'
        f"<p align=\"center\"><em>{CAPTION}</em><br>\n"
        f'<a href="{PAGES}"><b>▶ play tonight\'s variation</b></a> · '
        f'<a href="{PAPER}"><b>📄 read the paper</b></a></p>'
    )


def uptime_block(months: int) -> str:
    return (
        "```console\n"
        "$ docker compose ps\n"
        "NAME             IMAGE                 STATUS\n"
        f"ugur-cto         baksoft/cto:latest    Up {months} months (healthy)\n"
        f"client-prod      baksoft/*             Up ({CLIENT_PROJECTS}/{CLIENT_PROJECTS} healthy) · 99% uptime each\n"
        "ugur-api         dotnet:10             Up (healthy) · clean architecture, obviously\n"
        "ugur-devops      coolify/self-hosted   Up (healthy) · ships on green tests only\n"
        "ugur-architect   adr:latest            Up · writes the ADR before the code\n"
        "ugur-agents      ai/fleet              Up · I review, they type\n"
        "ugur-mir         python:3.13           Up · see above\n"
        "ugur-sleep       human:25              Exited (137)\n"
        "```"
    )
