"""Shared helpers for the knowledge-base test suite.

Dependency-light on purpose (PyYAML only) so the tests run both locally and in
CI with `pip install -r tests/requirements.txt`.

Everything here reads the repository as it is *today* — no hardcoded snapshot
of a past folder layout — so the suite keeps testing the real conventions
documented in `AGENTS.md`.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
CONFIG_PATH = PROJECT_ROOT / "mkdocs.yml"

#: Top-level folders inside `docs/` that hold assets, not documentation sections.
NON_SECTION_DIRS = {"assets"}

_FRONTMATTER = re.compile(r"\A---[ \t]*\n(?P<body>.*?)\n---[ \t]*\n", re.DOTALL)
_H1 = re.compile(r"^#\s+(?P<title>.+)$", re.MULTILINE)


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Parse `mkdocs.yml` (or any MkDocs config) into a dict."""
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Split an OKF page into (frontmatter dict, body)."""
    match = _FRONTMATTER.match(text)
    if not match:
        return {}, text
    try:
        meta = yaml.safe_load(match.group("body")) or {}
    except yaml.YAMLError:
        meta = {}
    return (meta if isinstance(meta, dict) else {}), text[match.end():]


def read_page(path: Path) -> tuple[dict[str, Any], str]:
    """Read a Markdown page and return (frontmatter, body)."""
    return split_frontmatter(path.read_text(encoding="utf-8"))


def first_heading(body: str) -> str | None:
    """Return the first level-1 heading of a page body, if any."""
    match = _H1.search(body)
    return match.group("title").strip() if match else None


def nav_paths(nav: Any) -> list[str]:
    """Every Markdown path referenced anywhere in the `nav` tree."""
    found: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, str):
            if node.endswith(".md"):
                found.append(node)
        elif isinstance(node, dict):
            for value in node.values():
                walk(value)
        elif isinstance(node, (list, tuple)):
            for value in node:
                walk(value)

    walk(nav)
    return found


def numbered_sections(nav: Any) -> dict[int, Any]:
    """Map the leading number of each top-level `nav` entry to its value.

    `1. Concepts: ...` -> ``{1: [...]}``; `4a. AI Coding Agents` -> ``{4: [...]}``.
    """
    sections: dict[int, Any] = {}
    for item in nav or []:
        if not isinstance(item, dict):
            continue
        for title, value in item.items():
            match = re.match(r"^(?P<num>\d+)(?P<suffix>[a-z]?)[.)]?\s+", str(title))
            if match:
                sections.setdefault(int(match.group("num")), value)
    return sections


def section_dirs(docs_dir: Path = DOCS_DIR) -> list[Path]:
    """Top-level documentation folders (everything except `assets/`)."""
    return sorted(
        path
        for path in docs_dir.iterdir()
        if path.is_dir() and path.name not in NON_SECTION_DIRS
    )


def docs_pages(docs_dir: Path = DOCS_DIR) -> list[Path]:
    """Every Markdown page of the knowledge base."""
    return sorted(docs_dir.rglob("*.md"))


def readme_for(folder: Path) -> Path | None:
    """Case-insensitive lookup of the index page of a section folder."""
    for child in sorted(folder.iterdir()):
        if (
            child.is_file()
            and child.suffix.lower() == ".md"
            and child.name.lower().startswith("readme")
        ):
            return child
    return None


def relative(path: Path, base: Path = DOCS_DIR) -> str:
    """Repository-relative POSIX path (what `mkdocs.yml` uses)."""
    return path.relative_to(base).as_posix()
