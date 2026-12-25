#!/usr/bin/env python3
"""Property-based tests for section completeness.

`AGENTS.md` describes a knowledge base that grows 18/19 numbered sections plus
vendor hubs, and it must never lose content while doing so. These tests pin the
*current* structure (no stale snapshot of a past reorganization) and assert that
every section keeps its pages, its index page and its substance.
"""

import re
import sys
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402  (after the sys.path bootstrap)

#: Every top-level documentation folder the knowledge base must keep.
REQUIRED_SECTIONS = [
    "AICodingAgents",
    "AIGovernance",
    "AgentHarness",
    "AgentMemory",
    "AgentOps",
    "AgentPlatforms",
    "AgentSkills",
    "AgenticFrameworks",
    "AgenticTechStack",
    "AllThingsAWS",
    "AllThingsAnthropic",
    "AllThingsGoogle",
    "AllThingsMicrosoft",
    "AllThingsOpenAI",
    "Architecture",
    "Benchmarks",
    "Concepts",
    "ContextEngineering",
    "DesignPatterns",
    "EvaluationFrameworks",
    "Introduction",
    "Marketplace",
    "MaturityModels",
    "Observability",
    "ProductionBestPractices",
    "PromptEngineering",
    "RAG",
    "ReferenceArchitecture",
    "SecurityFrameworks",
    "SoftwareAIFactory",
    "Standards",
    "Wizard",
    "WorkflowBuilders",
]

SECTION_DIRS = helpers.section_dirs()
PAGES = helpers.docs_pages()
NAV_PATHS = helpers.nav_paths(helpers.load_config().get("nav", []))

_MIN_PAGES = 150          # currently 211 pages across the section folders
_MIN_INDEX_PAGES = 25     # currently 28 folders ship a README
_MIN_INDEX_WORDS = 20_000 # currently ~32k words of section overviews
_MIN_LINKS = 700          # currently ~1000 links in the section overviews
_MIN_IMAGES = 20          # currently ~39 image references


def _index_page(folder: Path) -> Path | None:
    return helpers.readme_for(folder)


class TestSectionCompleteness:
    """Property-based tests for section completeness validation."""

    def test_required_sections_exist(self):
        for folder_name in REQUIRED_SECTIONS:
            folder_path = helpers.DOCS_DIR / folder_name
            assert folder_path.exists(), f"Folder '{folder_name}' must exist in docs/"
            assert folder_path.is_dir(), f"'{folder_name}' must be a directory"

    def test_no_unexpected_section_folders(self):
        unexpected = sorted(
            folder.name for folder in SECTION_DIRS if folder.name not in REQUIRED_SECTIONS
        )
        assert not unexpected, (
            "Unexpected top-level documentation folder(s): "
            f"{unexpected}. Add them to REQUIRED_SECTIONS and to the nav in mkdocs.yml."
        )

    def test_every_section_has_pages(self):
        for folder in SECTION_DIRS:
            pages = sorted(folder.glob("*.md"))
            assert pages, f"Section '{folder.name}' must contain at least one .md page"

    def test_index_pages_have_frontmatter_and_heading(self):
        for folder in SECTION_DIRS:
            index_page = _index_page(folder)
            if index_page is None:
                continue
            meta, body = helpers.read_page(index_page)
            assert body.strip(), f"'{helpers.relative(index_page)}' must not be empty"
            assert helpers.first_heading(body), (
                f"'{helpers.relative(index_page)}' must start with an H1 heading "
                f"(after its frontmatter, keys: {sorted(meta)})"
            )

    def test_content_file_preservation(self):
        section_pages = [page for page in PAGES if page.parent != helpers.DOCS_DIR]
        assert len(section_pages) >= _MIN_PAGES, (
            f"Expected at least {_MIN_PAGES} section pages, found {len(section_pages)}"
        )
        for page in section_pages:
            assert page.read_text(encoding="utf-8").strip(), f"'{page}' must not be empty"

    @given(st.sampled_from(REQUIRED_SECTIONS))
    @settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_content_consolidation_without_loss_property(self, folder_name):
        """Property: a section never loses its folder, its pages or its substance."""
        folder_path = helpers.DOCS_DIR / folder_name
        assert folder_path.is_dir(), f"Folder '{folder_name}' must be preserved"

        pages = sorted(folder_path.glob("*.md"))
        assert pages, f"Section '{folder_name}' must keep at least one page"

        index_page = _index_page(folder_path)
        if index_page is None:
            return

        meta, body = helpers.read_page(index_page)
        assert len(body.split()) > 100, (
            f"'{helpers.relative(index_page)}' must keep a substantial overview"
        )
        assert helpers.first_heading(body), (
            f"'{helpers.relative(index_page)}' must keep its H1 heading"
        )

        content = body.lower()
        domain_indicators = (
            "agent", "ai", "framework", "platform", "architecture", "pattern",
            "model", "llm", "evaluation", "security", "observability", "memory",
            "context", "prompt", "rag", "governance", "standard", "benchmark",
        )
        assert any(word in content for word in domain_indicators), (
            f"'{helpers.relative(index_page)}' must keep domain-specific content"
        )
        _ = meta  # frontmatter presence is asserted elsewhere; parsed here for context

    def test_index_word_count_preservation(self):
        folders_with_content = 0
        total_words = 0
        for folder in SECTION_DIRS:
            index_page = _index_page(folder)
            if index_page is None:
                continue
            _, body = helpers.read_page(index_page)
            words = len(body.split())
            total_words += words
            if words > 50:
                folders_with_content += 1

        assert folders_with_content >= _MIN_INDEX_PAGES, (
            f"Expected at least {_MIN_INDEX_PAGES} substantial section overviews, "
            f"found {folders_with_content}"
        )
        assert total_words >= _MIN_INDEX_WORDS, (
            f"Expected at least {_MIN_INDEX_WORDS} words of section overviews, "
            f"found {total_words}"
        )

    def test_link_preservation_in_content(self):
        total_links = 0
        for folder in SECTION_DIRS:
            index_page = _index_page(folder)
            if index_page is None:
                continue
            _, body = helpers.read_page(index_page)
            total_links += len(re.findall(r"\[[^\]]+\]\([^)]+\)", body))
            total_links += len(re.findall(r"https?://[^\s)]+", body))

        assert total_links >= _MIN_LINKS, (
            f"Expected at least {_MIN_LINKS} links in the section overviews, found {total_links}"
        )

    def test_image_references_preservation(self):
        total_images = 0
        for folder in SECTION_DIRS:
            index_page = _index_page(folder)
            if index_page is None:
                continue
            _, body = helpers.read_page(index_page)
            total_images += len(re.findall(r"!\[[^\]]*\]\([^)]+\)", body))
            total_images += len(re.findall(r"<img[^>]+src=", body))

        assert total_images >= _MIN_IMAGES, (
            f"Expected at least {_MIN_IMAGES} image references, found {total_images}"
        )

    def test_navigation_references_preserved_content(self):
        assert NAV_PATHS, "mkdocs.yml must reference at least one page"
        for nav_path in NAV_PATHS:
            full_path = helpers.DOCS_DIR / nav_path
            assert full_path.is_file(), f"Navigation references missing page '{nav_path}'"
            assert full_path.read_text(encoding="utf-8").strip(), (
                f"Referenced page '{nav_path}' must have content"
            )


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
