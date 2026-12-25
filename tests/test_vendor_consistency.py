#!/usr/bin/env python3
"""Property-based tests for the vendor hub sections (`docs/AllThings*/`).

Per `AGENTS.md`, the `AllThings*` pages are **index hubs**, not content stores:
each one opens with OKF frontmatter, summarises the vendor, and links back to
the topical sections where the real depth lives. These tests enforce that
consistent shape instead of a fixed keyword list.
"""

import re
import sys
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402  (after the sys.path bootstrap)

VENDOR_DIRS = [
    "AllThingsAWS",
    "AllThingsGoogle",
    "AllThingsMicrosoft",
    "AllThingsAnthropic",
    "AllThingsOpenAI",
]

#: OKF frontmatter keys every vendor hub must carry (see AGENTS.md).
REQUIRED_FRONTMATTER = {"type", "title", "description", "tags", "timestamp"}

#: Concept families a vendor hub must cover (at least one word each).
CONCEPT_FAMILIES = {
    "platform": ("platform", "ecosystem", "service", "cloud"),
    "tooling": ("tool", "sdk", "api", "library", "framework"),
    "delivery": ("integration", "workflow", "pipeline", "deploy", "runtime"),
}

#: A hub links back into the knowledge base rather than duplicating it.
MIN_INTERNAL_LINKS = 10
MIN_WORDS = 250
MIN_H2_SECTIONS = 3


def _vendor_page(vendor_dir: str) -> Path:
    return helpers.DOCS_DIR / vendor_dir / "README.md"


class TestVendorSectionConsistency:
    """Property-based tests for vendor section consistency validation."""

    def test_all_vendor_directories_exist(self):
        for vendor_dir in VENDOR_DIRS:
            vendor_path = helpers.DOCS_DIR / vendor_dir
            assert vendor_path.is_dir(), f"Vendor directory '{vendor_dir}' must exist"

    def test_all_vendor_readmes_exist(self):
        for vendor_dir in VENDOR_DIRS:
            assert _vendor_page(vendor_dir).is_file(), f"README.md must exist in '{vendor_dir}'"

    def test_vendor_naming_convention_consistency(self):
        for vendor_dir in VENDOR_DIRS:
            assert vendor_dir.startswith("AllThings"), (
                f"Vendor directory '{vendor_dir}' must start with 'AllThings'"
            )
            assert len(vendor_dir) > len("AllThings"), (
                f"Vendor directory '{vendor_dir}' must name the vendor after 'AllThings'"
            )

    def test_vendor_frontmatter_is_valid_okf(self):
        for vendor_dir in VENDOR_DIRS:
            page = _vendor_page(vendor_dir)
            meta, _ = helpers.read_page(page)
            missing = REQUIRED_FRONTMATTER - set(meta)
            assert not missing, (
                f"'{helpers.relative(page)}' is missing OKF frontmatter keys: {sorted(missing)}"
            )
            assert meta["type"] == "Vendor Hub", (
                f"'{helpers.relative(page)}' must use type 'Vendor Hub', found {meta['type']!r}"
            )
            assert isinstance(meta["tags"], list) and meta["tags"], (
                f"'{helpers.relative(page)}' must list at least one tag"
            )

    @given(st.sampled_from(VENDOR_DIRS))
    @settings(max_examples=len(VENDOR_DIRS), deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_vendor_section_consistency_property(self, vendor_dir):
        """Property: every vendor hub keeps the same documented shape."""
        page = _vendor_page(vendor_dir)
        assert page.is_file(), f"README.md must exist for {vendor_dir}"

        _, body = helpers.read_page(page)
        assert len(body.split()) >= MIN_WORDS, (
            f"'{vendor_dir}/README.md' must keep a substantive overview "
            f"(>= {MIN_WORDS} words, found {len(body.split())})"
        )
        assert helpers.first_heading(body), (
            f"'{vendor_dir}/README.md' must open with an H1 heading"
        )

        h2_count = len(re.findall(r"^##\s+", body, re.MULTILINE))
        assert h2_count >= MIN_H2_SECTIONS, (
            f"'{vendor_dir}/README.md' must keep at least {MIN_H2_SECTIONS} H2 sections, "
            f"found {h2_count}"
        )

        internal_links = len(re.findall(r"\]\([^)]+\.md(?:#[^)]*)?\)", body))
        assert internal_links >= MIN_INTERNAL_LINKS, (
            f"'{vendor_dir}/README.md' is an index hub: expected at least "
            f"{MIN_INTERNAL_LINKS} links into the knowledge base, found {internal_links}"
        )

        content = body.lower()
        for family, words in CONCEPT_FAMILIES.items():
            assert any(word in content for word in words), (
                f"'{vendor_dir}/README.md' must cover the {family} family {words}"
            )

        vendor_name = vendor_dir.replace("AllThings", "").lower()
        assert vendor_name in content, (
            f"'{vendor_dir}/README.md' must mention the vendor name '{vendor_name}'"
        )

    def test_vendor_content_uniqueness(self):
        contents = {
            vendor_dir: helpers.read_page(_vendor_page(vendor_dir))[1].lower()
            for vendor_dir in VENDOR_DIRS
        }

        for index, vendor_one in enumerate(VENDOR_DIRS):
            for vendor_two in VENDOR_DIRS[index + 1:]:
                words_one = set(contents[vendor_one].split())
                words_two = set(contents[vendor_two].split())
                if not words_one or not words_two:
                    continue
                similarity = len(words_one & words_two) / len(words_one | words_two)
                assert similarity < 0.8, (
                    f"'{vendor_one}' and '{vendor_two}' are too similar "
                    f"({similarity:.0%}) — each hub must stay vendor-specific"
                )

    def test_vendor_section_completeness(self):
        for vendor_dir in VENDOR_DIRS:
            page = _vendor_page(vendor_dir)
            _, body = helpers.read_page(page)
            assert len(body.split()) >= MIN_WORDS, (
                f"'{vendor_dir}/README.md' should have comprehensive content"
            )
            assert len(re.findall(r"^##\s+", body, re.MULTILINE)) >= MIN_H2_SECTIONS, (
                f"'{vendor_dir}/README.md' should have at least {MIN_H2_SECTIONS} main sections"
            )

    def test_vendor_hubs_are_in_the_navigation(self):
        nav_paths = helpers.nav_paths(helpers.load_config().get("nav", []))
        for vendor_dir in VENDOR_DIRS:
            expected = f"{vendor_dir}/README.md"
            assert expected in nav_paths, (
                f"Vendor hub '{expected}' must be reachable from the mkdocs.yml nav"
            )


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
