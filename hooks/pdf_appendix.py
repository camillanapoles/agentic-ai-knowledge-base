"""PDF-only MkDocs hook — make sure *every* Markdown page lands in the PDF.

`mkdocs-with-pdf` renders only the pages reachable from `nav`, so any file that
exists in `docs/` but was never added to the `nav` in `mkdocs.yml` (changelogs,
newly ingested articles, work-in-progress notes) is silently dropped from the
export. This hook appends those files to the navigation as an "Appendix"
section, right before the PDF is generated.

It is declared only in `mkdocs-pdf.yml`, so the HTML site navigation is left
exactly as authored in `mkdocs.yml`.
"""

import re
from pathlib import Path

APPENDIX_TITLE = 'Appendix — pages outside the main navigation'
_H1 = re.compile(r'^#\s+(.+)', re.MULTILINE)


def _nav_paths(nav, found=None):
    """Collect every file path referenced anywhere in the nav tree."""
    if found is None:
        found = set()
    if isinstance(nav, str):
        found.add(nav)
    elif isinstance(nav, dict):
        for value in nav.values():
            _nav_paths(value, found)
    elif isinstance(nav, (list, tuple)):
        for value in nav:
            _nav_paths(value, found)
    return found


def _page_title(path: Path) -> str:
    try:
        text = path.read_text(encoding='utf-8', errors='ignore')
    except OSError:
        text = ''
    match = _H1.search(text)
    if match:
        return match.group(1).strip()
    return path.stem.replace('-', ' ').replace('_', ' ').title()


def on_config(config):
    nav = config.get('nav')
    if not nav:
        return config

    docs_dir = Path(config['docs_dir'])
    listed = _nav_paths(nav)

    missing = []
    for md_file in sorted(docs_dir.rglob('*.md')):
        rel = md_file.relative_to(docs_dir).as_posix()
        if rel not in listed:
            missing.append(md_file)

    if not missing:
        return config

    appendix = [
        {_page_title(page): page.relative_to(docs_dir).as_posix()}
        for page in missing
    ]
    nav.append({APPENDIX_TITLE: appendix})

    print(f'[pdf_appendix] {len(missing)} page(s) outside the nav added to the PDF:')
    for path in missing:
        print(f'  + {path.relative_to(docs_dir).as_posix()}')

    return config
