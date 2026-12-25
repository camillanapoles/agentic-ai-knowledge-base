#!/usr/bin/env python3
"""Property-based tests for the MkDocs configuration (`mkdocs.yml`).

The site (ReadTheDocs) and the PDF export (`mkdocs-pdf.yml`, which `INHERIT`s
this file) both depend on the contract tested here:

* the config parses and keeps its required keys;
* the Material theme is configured through a valid palette and custom assets;
* the navigation keeps the numbered 1..19 section structure plus `Home`,
  *What's New* and the *Knowledge Graph*;
* every `nav` entry points at a page that exists and is not empty;
* no page silently disappears from the navigation: pages kept out of the menu
  must be listed in :data:`ALLOWED_ORPHANS` (see `AGENTS.md`, step 7 of the
  ingest workflow).
"""

import re
import sys
from pathlib import Path

import pytest
import yaml
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402  (after the sys.path bootstrap)

CONFIG = helpers.load_config()
NAV = CONFIG.get("nav", [])
NAV_PATHS = helpers.nav_paths(NAV)
DOCS_PAGES = helpers.docs_pages()

#: Valid Material for MkDocs palette colours.
MATERIAL_COLORS = {
    "red", "pink", "purple", "deep purple", "indigo", "blue", "light blue",
    "cyan", "teal", "green", "light green", "lime", "yellow", "amber",
    "orange", "deep orange", "brown", "grey", "blue grey", "black", "white",
}

#: Feature flags Material understands, by namespace.
MATERIAL_FEATURE_NAMESPACES = (
    "navigation.", "search.", "content.", "header.", "footer.", "toc.",
    "announce.", "instances.",
)

#: Pages that intentionally live outside the menu (changelogs and articles that
#: the PDF export picks up through `hooks/pdf_appendix.py`).
ALLOWED_ORPHANS = {
    "log.md",
    "ingest-log.md",
    "AgentOps/ai-native-sdlc.md",
    "Architecture/multi-agent-design-mass.md",
    "ContextEngineering/cache-engineering.md",
    "ReferenceArchitecture/deep-research-architectures.md",
    "SecurityFrameworks/berkeley-agentic-ai-risk-profile.md",
}

#: Top-level sections that must exist, numbered 1..19 in the navigation.
EXPECTED_SECTION_NUMBERS = set(range(1, 20))


def _palette_entries(theme):
    """Normalise `theme.palette` (dict, or list of dicts) to a list."""
    palette = theme.get("palette", {})
    if isinstance(palette, dict):
        return [palette]
    return [entry for entry in palette if isinstance(entry, dict)]


class TestMkDocsConfiguration:
    """Property-based tests for MkDocs configuration validation."""

    def test_mkdocs_config_exists_and_valid_yaml(self):
        assert helpers.CONFIG_PATH.exists(), "mkdocs.yml file must exist"
        assert isinstance(CONFIG, dict) and CONFIG, "mkdocs.yml must be a YAML mapping"

    def test_required_mkdocs_fields_present(self):
        for field in ("site_name", "theme", "nav", "docs_dir"):
            assert field in CONFIG, f"Required field '{field}' must be present in mkdocs.yml"

        assert (helpers.PROJECT_ROOT / CONFIG["docs_dir"]).is_dir(), (
            f"docs_dir '{CONFIG['docs_dir']}' must exist"
        )

    def test_material_theme_configuration(self):
        theme = CONFIG.get("theme", {})
        assert theme.get("name") == "material", "Theme must be 'material'"

        entries = _palette_entries(theme)
        assert entries, "theme.palette must configure at least one colour scheme"

        primaries = [e["primary"] for e in entries if "primary" in e]
        if primaries:
            for primary in primaries:
                assert primary in MATERIAL_COLORS, (
                    f"'{primary}' is not a Material palette colour"
                )

        features = theme.get("features", [])
        assert features, "theme.features must enable at least one feature"
        for feature in features:
            assert isinstance(feature, str) and feature.startswith(MATERIAL_FEATURE_NAMESPACES), (
                f"'{feature}' is not a known Material feature flag"
            )

    def test_custom_directory_and_extra_css_exist(self):
        theme = CONFIG.get("theme", {})
        custom_dir = theme.get("custom_dir")
        assert custom_dir, "theme.custom_dir must point at the site assets"
        custom_path = helpers.PROJECT_ROOT / custom_dir
        assert custom_path.is_dir(), f"theme.custom_dir '{custom_dir}' must exist"

        for stylesheet in theme.get("extra_css", []):
            css_path = custom_path / stylesheet
            assert css_path.is_file(), f"extra_css '{stylesheet}' must exist in {custom_dir}"

    def test_navigation_keeps_numbered_section_structure(self):
        sections = helpers.numbered_sections(NAV)
        assert set(sections) == EXPECTED_SECTION_NUMBERS, (
            "Navigation must keep the numbered 1..19 sections; found "
            f"{sorted(sections)}"
        )

        for number, value in sections.items():
            assert isinstance(value, list), (
                f"Section {number} must group its pages in a list, not a single file"
            )
            assert value, f"Section {number} must not be empty"

    def test_navigation_exposes_home_and_knowledge_graph(self):
        titles = [key for item in NAV if isinstance(item, dict) for key in item]
        assert "Home" in titles, "Navigation must expose a Home entry"
        assert "Knowledge Graph" in titles, "Navigation must expose the Knowledge Graph entry"
        assert NAV_PATHS[0] == "index.md", "Home must be the first navigation entry"

    @given(st.sampled_from(NAV_PATHS))
    @settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_every_nav_entry_points_at_a_real_page(self, nav_path):
        page = helpers.DOCS_DIR / nav_path
        assert page.is_file(), f"Navigation references a missing page: {nav_path}"
        assert page.read_text(encoding="utf-8").strip(), f"Page '{nav_path}' must not be empty"

    @given(st.sampled_from([helpers.relative(page) for page in DOCS_PAGES]))
    @settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_no_page_silently_leaves_the_navigation(self, page_path):
        """Content preservation: every page is reachable or explicitly allowlisted."""
        assert page_path in NAV_PATHS or page_path in ALLOWED_ORPHANS, (
            f"'{page_path}' is not in the mkdocs.yml nav. Add it to the navigation "
            "(AGENTS.md ingest workflow, step 7) or to ALLOWED_ORPHANS in this test."
        )

    def test_allowed_orphans_still_exist(self):
        for orphan in ALLOWED_ORPHANS:
            assert (helpers.DOCS_DIR / orphan).is_file(), (
                f"Allowlisted orphan '{orphan}' no longer exists — drop it from ALLOWED_ORPHANS"
            )

    def test_yaml_structure_integrity(self):
        text = helpers.CONFIG_PATH.read_text(encoding="utf-8")
        config = yaml.safe_load(text)
        assert config is not None, "mkdocs.yml must parse as YAML"

        reparsed = yaml.safe_load(yaml.dump(config, default_flow_style=False))
        assert reparsed["site_name"] == config["site_name"]
        assert reparsed["theme"]["name"] == config["theme"]["name"]
        assert helpers.nav_paths(reparsed["nav"]) == NAV_PATHS


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
