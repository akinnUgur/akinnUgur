import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "calendar.json"
MODEL_DIR = os.environ.get("MODEL_DIR")
README = (
    "# hi\n<!-- variation:start -->\nold\n<!-- variation:end -->\n"
    "mid\n<!-- uptime:start -->\nold\n<!-- uptime:end -->\nend\n"
)


def _run(tmp_path, model_dir):
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "nightly.py"), "--model-dir", str(model_dir),
         "--site-dir", str(tmp_path / "site"), "--readme", str(tmp_path / "README.md"),
         "--calendar-file", str(FIXTURE), "--today", "2026-12-10"],
        capture_output=True, text=True,
    )


@pytest.mark.model
@pytest.mark.skipif(not MODEL_DIR, reason="MODEL_DIR not set")
def test_nightly_writes_site_and_readme(tmp_path):
    (tmp_path / "README.md").write_text(README)
    r = _run(tmp_path, MODEL_DIR)
    assert r.returncode == 0, r.stderr
    data = json.loads((tmp_path / "site" / "variation.json").read_text())
    assert data["seed"] == 20261210 and data["K"] in (4, 8, 12, 16)
    assert (tmp_path / "site" / "variation.svg").read_text().startswith("<svg")
    text = (tmp_path / "README.md").read_text()
    assert "variation.svg?v=20261210" in text and "Up 23 months" in text
    assert text.startswith("# hi\n") and text.endswith("end\n")

    first = text
    r2 = _run(tmp_path, MODEL_DIR)
    assert r2.returncode == 0, r2.stderr
    assert (tmp_path / "README.md").read_text() == first


def test_nightly_bad_model_dir_leaves_readme(tmp_path):
    (tmp_path / "README.md").write_text(README)
    r = _run(tmp_path, tmp_path / "nope")
    assert r.returncode != 0
    assert (tmp_path / "README.md").read_text() == README
