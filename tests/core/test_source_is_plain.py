"""Fails if a source file holds hidden characters or runs decoded text."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIDDEN = re.compile("[\ufe00-\ufe0f\U000e0100-\U000e01ef]{8,}")
RUNS = re.compile(r"\b(?:exec|eval)\s*\(")
DECODES = re.compile(r"b64decode|decompress")
MAX_LINE = 2000


def problems(text):
    found = []
    if HIDDEN.search(text):
        found.append("hidden characters")
    if RUNS.search(text) and DECODES.search(text):
        found.append("runs decoded text")
    if any(len(line) > MAX_LINE for line in text.splitlines()):
        found.append("a line over %d characters" % MAX_LINE)
    return found


def test_source_files_are_plain_code():
    names = subprocess.run(
        ["git", "ls-files", "*.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    assert names
    bad = {
        name: problems((ROOT / name).read_text(encoding="utf-8", errors="replace"))
        for name in names
        if (ROOT / name).is_file()
    }
    assert {name: why for name, why in bad.items() if why} == {}
