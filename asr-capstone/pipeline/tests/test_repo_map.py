"""The indexes that say where things are must list everything that is there.

The capstone folder has four index files: its own README.md (the map), tools/README.md,
findings/README.md and notebooks/README.md. A new tool, results folder, notebook or
document that is not added to its index is invisible to the next reader, so each test here
fails with the names that are missing. The fix is always the same: add a line to the index.

Only files that git tracks are checked, so nothing ignored (keys, drafts, built pages)
has to be listed.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

CAPSTONE = Path(__file__).resolve().parents[2]

#: WHERE-I-LEFT-OFF.md holds the present. Past this length, move its oldest entries,
#: unchanged, to the top of WHERE-I-LEFT-OFF-archive.md (README.md, "Where new things go").
NOTES_LIMIT = 1200


def tracked(folder: str) -> tuple[set[str], set[str]]:
    """The files and the folders that git tracks directly inside a folder of the capstone."""
    try:
        listed = subprocess.run(["git", "ls-files", folder], cwd=CAPSTONE, capture_output=True,
                                text=True, check=True).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git is not available here, so there is no list of tracked files")
    files, folders = set(), set()
    for path in listed:
        inside = Path(path).relative_to(folder).parts
        (files if len(inside) == 1 else folders).add(inside[0])
    return files, folders


def missing(names: set[str], index: Path) -> list[str]:
    """The names an index does not mention. A mention is the name written as code or in a
    path: just after a backtick or a slash, and just before one."""
    text = index.read_text(encoding="utf-8")
    return sorted(n for n in names if not re.search(r"[`/]" + re.escape(n) + r"[`/]", text))


def test_every_tool_is_in_the_tools_index():
    files, folders = tracked("tools")
    names = {f for f in files if f != "README.md"} | folders
    assert not missing(names, CAPSTONE / "tools" / "README.md"), "add these to tools/README.md"


def test_every_results_folder_is_in_the_findings_index():
    _, folders = tracked("findings")
    assert not missing(folders, CAPSTONE / "findings" / "README.md"), "add these to findings/README.md"


def test_every_notebook_is_in_the_notebooks_index():
    files, _ = tracked("notebooks")
    notebooks = {f for f in files if f.endswith(".ipynb")}
    assert not missing(notebooks, CAPSTONE / "notebooks" / "README.md"), "add these to notebooks/README.md"


def test_every_document_and_folder_is_on_the_map():
    files, folders = tracked(".")
    names = {f for f in files if f != "README.md"} | folders
    assert not missing(names, CAPSTONE / "README.md"), "add these to asr-capstone/README.md"


def test_the_notes_file_is_still_short():
    lines = len((CAPSTONE / "WHERE-I-LEFT-OFF.md").read_text(encoding="utf-8").splitlines())
    assert lines <= NOTES_LIMIT, (
        f"WHERE-I-LEFT-OFF.md is {lines} lines. Move its oldest entries, unchanged, to the top "
        f"of WHERE-I-LEFT-OFF-archive.md until it is under {NOTES_LIMIT}.")
