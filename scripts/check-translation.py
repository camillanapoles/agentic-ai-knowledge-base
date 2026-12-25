#!/usr/bin/env python3
"""QA mecânico do framework de tradução pt-BR.

Compara uma página original (inglês) com a sua tradução e verifica as regras
que dá para checar sem julgamento humano — as demais estão na revisão
adversária descrita em `translation/README.md` (seção 10.2).

    python scripts/check-translation.py docs/X/y.md docs-pt-br/X/y.md
    python scripts/check-translation.py --all          # lê translation/pairs.yaml

Regras verificadas
------------------
1. Frontmatter: mesmas chaves; `type`, `tags` e `timestamp` idênticos.
2. Headings: mesma quantidade, mesmos níveis, na mesma ordem.
3. Blocos de código: mesma quantidade, mesma linguagem e conteúdo idêntico,
   exceto linhas de comentário — que devem estar traduzidas.
4. `code` inline: mesmo conjunto dos dois lados (identificadores não mudam).
5. Links: mesmos destinos, na mesma ordem; links internos `.md` precisam existir.
6. Imagens: mesmos `src` e `alt` preenchido na tradução.
7. Termos `keep_en` / `keep_en_gloss` presentes no original aparecem na tradução.
8. Termos da lista `avoid` não aparecem na tradução.
9. Nenhum parágrafo de prosa copiado do original.

Saída: relatório por par, código de saída 1 se houver qualquer violação.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_GLOSSARY = ROOT / "translation" / "glossary.yaml"
DEFAULT_PAIRS = ROOT / "translation" / "pairs.yaml"

FRONTMATTER = re.compile(r"\A---[ \t]*\n(?P<body>.*?)\n---[ \t]*\n", re.DOTALL)
FENCE = re.compile(r"^```(?P<lang>[^\s`]*)\s*$")
HEADING = re.compile(r"^(?P<level>#{1,6})\s+(?P<text>.*\S)\s*$")
LINK = re.compile(r"(?<!!)\[(?P<text>[^\]]*)\]\((?P<target>[^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMAGE = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<src>[^)\s]+)")
INLINE_CODE = re.compile(r"`(?P<code>[^`\n]+)`")
COMMENT_START = ("#", "//", "--", "<!--", "/*", "*", ";")
PROSE_SKIP_PREFIXES = ("#", "|", "-", "*", "+", ">", "!", "```", "~~~", "---", "<")

MIN_PROSE_WORDS = 6


# --------------------------------------------------------------------------- #
# parsing
# --------------------------------------------------------------------------- #
class Page:
    """Estrutura relevante de uma página Markdown, sem dependência de tema."""

    def __init__(self, path: Path) -> None:
        self.path = path
        text = path.read_text(encoding="utf-8")
        match = FRONTMATTER.match(text)
        if match:
            self.frontmatter = yaml.safe_load(match.group("body")) or {}
            self.body = text[match.end():]
        else:
            self.frontmatter = {}
            self.body = text

        self.headings: list[tuple[int, str]] = []
        self.fences: list[tuple[str, list[str]]] = []
        self.prose: list[str] = []
        self._parse()

    def _parse(self) -> None:
        lines = self.body.splitlines()
        i = 0
        buffer: list[str] = []

        def flush() -> None:
            if buffer:
                text = " ".join(part.strip() for part in buffer).strip()
                if text:
                    self.prose.append(text)
                buffer.clear()

        while i < len(lines):
            line = lines[i]
            fence = FENCE.match(line)
            if fence:
                flush()
                lang = fence.group("lang")
                block: list[str] = []
                i += 1
                while i < len(lines) and not FENCE.match(lines[i]):
                    block.append(lines[i])
                    i += 1
                self.fences.append((lang, block))
                i += 1
                continue

            heading = HEADING.match(line)
            if heading:
                flush()
                self.headings.append((len(heading.group("level")), heading.group("text")))
                i += 1
                continue

            if not line.strip():
                flush()
                i += 1
                continue

            if line.lstrip().startswith(PROSE_SKIP_PREFIXES):
                flush()
                i += 1
                continue

            buffer.append(line)
            i += 1

        flush()

    @property
    def code_only(self) -> str:
        """Body with fenced blocks removed (for inline-code / link scanning)."""
        lines = self.body.splitlines()
        out: list[str] = []
        inside = False
        for line in lines:
            if FENCE.match(line):
                inside = not inside
                continue
            if not inside:
                out.append(line)
        return "\n".join(out)

    def inline_codes(self) -> set[str]:
        return {m.group("code") for m in INLINE_CODE.finditer(self.code_only)}

    def links(self) -> list[tuple[str, str]]:
        return [(m.group("text"), m.group("target")) for m in LINK.finditer(self.code_only)]

    def images(self) -> list[tuple[str, str]]:
        return [(m.group("alt"), m.group("src")) for m in IMAGE.finditer(self.code_only)]


# --------------------------------------------------------------------------- #
# checks
# --------------------------------------------------------------------------- #
def load_glossary(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    keep: list[str] = [str(item) for item in data.get("keep_en", [])]
    keep += [str(item["en"]) for item in data.get("keep_en_gloss", []) if "en" in item]
    avoid = data.get("avoid", [])
    return {
        "keep_en": sorted({term for term in keep if term.strip()}),
        "avoid": [str(item["term"] if isinstance(item, dict) else item) for item in avoid],
    }


def _term_present(term: str, text: str) -> bool:
    """Case-insensitive presence test with word-ish boundaries."""
    pattern = re.compile(rf"(?<![\w-]){re.escape(term)}(?![\w-])", re.IGNORECASE)
    return pattern.search(text) is not None


def _is_comment(line: str) -> bool:
    return line.lstrip().startswith(COMMENT_START)


def _has_letters(text: str) -> bool:
    return any(char.isalpha() for char in text)


def check_pair(source: Path, target: Path, glossary: dict) -> list[str]:
    problems: list[str] = []
    src, tgt = Page(source), Page(target)

    # 1. frontmatter -------------------------------------------------------
    src_keys, tgt_keys = set(src.frontmatter), set(tgt.frontmatter)
    if src_keys != tgt_keys:
        problems.append(
            f"[1] frontmatter: chaves divergentes "
            f"(faltando: {sorted(src_keys - tgt_keys)}, extra: {sorted(tgt_keys - src_keys)})"
        )
    for key in ("type", "tags", "timestamp", "title"):
        if key == "title":
            continue
        if key in src.frontmatter and src.frontmatter.get(key) != tgt.frontmatter.get(key):
            problems.append(f"[1] frontmatter: '{key}' deve permanecer idêntico ao original")
    if "title" in tgt.frontmatter and not str(tgt.frontmatter["title"]).strip():
        problems.append("[1] frontmatter: 'title' vazio")

    # 2. headings ----------------------------------------------------------
    src_levels = [level for level, _ in src.headings]
    tgt_levels = [level for level, _ in tgt.headings]
    if src_levels != tgt_levels:
        problems.append(
            f"[2] headings: estrutura divergente "
            f"(original {src_levels} vs tradução {tgt_levels})"
        )
    for (_, src_text), (_, tgt_text) in zip(src.headings, tgt.headings):
        if src_text == tgt_text and src_text.lower().strip() not in {
            "anthropic sandbox runtime",
        }:
            problems.append(f"[2] heading não traduzido: '{src_text}'")
    if len(src.headings) > 1 and src.headings[0][0] != 1:
        problems.append("[2] o original não começa com H1 — revisar a página de origem")

    # 3. code fences -------------------------------------------------------
    if len(src.fences) != len(tgt.fences):
        problems.append(
            f"[3] blocos de código: {len(src.fences)} no original vs {len(tgt.fences)} na tradução"
        )
    for index, ((src_lang, src_block), (tgt_lang, tgt_block)) in enumerate(
        zip(src.fences, tgt.fences), start=1
    ):
        if src_lang != tgt_lang:
            problems.append(
                f"[3] bloco {index}: linguagem '{src_lang}' virou '{tgt_lang}'"
            )
        if len(src_block) != len(tgt_block):
            problems.append(
                f"[3] bloco {index}: {len(src_block)} linha(s) no original vs "
                f"{len(tgt_block)} na tradução"
            )
            continue
        for line_no, (src_line, tgt_line) in enumerate(zip(src_block, tgt_block), start=1):
            if src_line == tgt_line:
                if _is_comment(src_line) and _has_letters(src_line):
                    problems.append(
                        f"[3] bloco {index}, linha {line_no}: comentário não traduzido: "
                        f"'{src_line.strip()}'"
                    )
            elif not (_is_comment(src_line) and _is_comment(tgt_line)):
                problems.append(
                    f"[3] bloco {index}, linha {line_no}: código alterado "
                    f"('{src_line.strip()}' -> '{tgt_line.strip()}')"
                )

    # 4. inline code -------------------------------------------------------
    missing_codes = src.inline_codes() - tgt.inline_codes()
    extra_codes = tgt.inline_codes() - src.inline_codes()
    if missing_codes:
        problems.append(f"[4] code inline ausente na tradução: {sorted(missing_codes)}")
    if extra_codes:
        problems.append(f"[4] code inline inventado na tradução: {sorted(extra_codes)}")

    # 5. links -------------------------------------------------------------
    src_links, tgt_links = src.links(), tgt.links()
    src_targets = [target for _, target in src_links]
    tgt_targets = [target for _, target in tgt_links]
    if src_targets != tgt_targets:
        only_src = [t for t in src_targets if t not in tgt_targets]
        only_tgt = [t for t in tgt_targets if t not in src_targets]
        if only_src or only_tgt:
            problems.append(f"[5] destinos de link divergentes (faltando: {only_src}, extra: {only_tgt})")
        else:
            problems.append("[5] links: mesma lista de destinos, mas em ordem diferente")
    for _, target in src_links:
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        local = target.split("#")[0]
        if local and not (source.parent / local).exists():
            problems.append(f"[5] link interno quebrado no original: '{target}'")

    # 6. images ------------------------------------------------------------
    src_images, tgt_images = src.images(), tgt.images()
    if [src_ for _, src_ in src_images] != [src_ for _, src_ in tgt_images]:
        problems.append("[6] imagens: lista de 'src' divergente")
    for alt, _ in tgt_images:
        if not alt.strip():
            problems.append("[6] imagem sem alt text na tradução")

    # 7. keep_en -----------------------------------------------------------
    for term in glossary["keep_en"]:
        if _term_present(term, src.code_only) and not _term_present(term, tgt.code_only):
            problems.append(f"[7] termo 'keep_en' perdido na tradução: '{term}'")

    # 8. avoid -------------------------------------------------------------
    for term in glossary["avoid"]:
        if _term_present(term, tgt.code_only):
            problems.append(f"[8] termo proibido na tradução: '{term}'")

    # 9. prose copied ------------------------------------------------------
    src_prose = {text for text in src.prose if len(text.split()) >= MIN_PROSE_WORDS}
    for text in tgt.prose:
        if text in src_prose:
            problems.append(f"[9] parágrafo igual ao original (inglês esquecido): '{text[:80]}…'")

    return problems


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _pairs_from_manifest(path: Path) -> list[tuple[Path, Path]]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    pairs = []
    for entry in data.get("pairs", []):
        pairs.append((ROOT / entry["source"], ROOT / entry["translation"]))
    return pairs


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", nargs="?", help="página original (inglês)")
    parser.add_argument("target", nargs="?", help="página traduzida (pt-BR)")
    parser.add_argument("--all", action="store_true", help="verifica todos os pares de translation/pairs.yaml")
    parser.add_argument("--glossary", type=Path, default=DEFAULT_GLOSSARY)
    parser.add_argument("--pairs", type=Path, default=DEFAULT_PAIRS)
    args = parser.parse_args(list(argv) if argv is not None else None)

    glossary = load_glossary(args.glossary)

    if args.all:
        to_check = _pairs_from_manifest(args.pairs)
        if not to_check:
            print("Nenhum par em translation/pairs.yaml — nada a verificar.")
            return 0
    elif args.source and args.target:
        to_check = [(Path(args.source), Path(args.target))]
    else:
        parser.error("informe <source> <target> ou use --all")

    failures = 0
    for source, target in to_check:
        label = f"{source} -> {target}"
        if not source.is_file():
            print(f"ERRO  {label}\n  original não encontrado")
            failures += 1
            continue
        if not target.is_file():
            print(f"ERRO  {label}\n  tradução não encontrada")
            failures += 1
            continue

        problems = check_pair(source, target, glossary)
        if problems:
            failures += 1
            print(f"FALHA {label}")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print(f"OK    {label}")

    total = len(to_check)
    print(f"\n{total - failures}/{total} par(es) aprovado(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
