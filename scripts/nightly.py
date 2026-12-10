"""Nightly run: activity -> K -> model -> variation.json/svg -> README blocks.

Any failure exits non-zero before the README is touched, so the profile keeps yesterday's piece.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from profilegen.activity import daily_counts, fetch_calendar, last_7_days, pick_k, weekly_history  # noqa: E402
from profilegen.piece import generate  # noqa: E402
from profilegen.readme import replace_block, uptime_block, uptime_months, variation_block  # noqa: E402
from profilegen.svg import render_svg  # noqa: E402

LOGIN = "akinnUgur"
STATIC_ASSETS = ("header.png", "hello.wav")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model-dir", required=True, type=Path)
    ap.add_argument("--site-dir", required=True, type=Path)
    ap.add_argument("--readme", required=True, type=Path)
    ap.add_argument("--assets-dir", type=Path, default=ROOT / "assets")
    ap.add_argument("--calendar-file", type=Path, help="use a saved calendar instead of the GitHub API")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=None)
    args = ap.parse_args(argv)

    today = args.today or dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date()  # Istanbul
    if args.calendar_file:
        calendar = json.loads(args.calendar_file.read_text())
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set")
        calendar = fetch_calendar(LOGIN, token)

    counts = daily_counts(calendar)
    week = last_7_days(counts, today)
    K = pick_k(week, weekly_history(counts, today))
    seed = int(today.strftime("%Y%m%d"))
    piece = generate(args.model_dir, seed=seed, K=K, contributions=week, date=today.isoformat())
    svg = render_svg(piece)

    readme = args.readme.read_text(encoding="utf-8")
    new = replace_block(readme, "variation", variation_block(piece))
    new = replace_block(new, "uptime", uptime_block(uptime_months(today)))

    args.site_dir.mkdir(parents=True, exist_ok=True)
    (args.site_dir / "variation.json").write_text(piece.to_json(), encoding="utf-8")
    (args.site_dir / "variation.svg").write_text(svg, encoding="utf-8")
    for name in STATIC_ASSETS:
        if (args.assets_dir / name).exists():
            shutil.copy2(args.assets_dir / name, args.site_dir / name)
    if new != readme:
        tmp = args.readme.with_suffix(".md.tmp")
        tmp.write_text(new, encoding="utf-8")
        tmp.replace(args.readme)
    print(f"{today}: {week} contributions in 7 days -> K={K}, seed {seed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
