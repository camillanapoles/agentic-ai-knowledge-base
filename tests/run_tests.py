#!/usr/bin/env python3
"""Run the knowledge-base test suite.

    python tests/run_tests.py              # instala o que faltar e roda tudo
    python tests/run_tests.py -k vendor    # argumentos extras vão para o pytest

Os testes verificam as convenções descritas em `AGENTS.md`: estrutura das
seções, navegação do `mkdocs.yml`, consistência dos hubs de fornecedores e a
integridade das páginas. O QA das traduções pt-BR roda separadamente em
`scripts/check-translation.py`.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = PROJECT_ROOT / "tests"
REQUIREMENTS = TESTS_DIR / "requirements.txt"

REQUIRED_MODULES = ("pytest", "hypothesis", "yaml")


def _missing_modules() -> list[str]:
    missing = []
    for module in REQUIRED_MODULES:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    return missing


def _install_requirements() -> int:
    print(f"Instalando dependências de teste a partir de {REQUIREMENTS}...")
    return subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", str(REQUIREMENTS)],
        check=False,
    ).returncode


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)

    missing = _missing_modules()
    if missing:
        print(f"Módulos ausentes: {', '.join(missing)}")
        if _install_requirements() != 0:
            print("Falha ao instalar as dependências de teste.", file=sys.stderr)
            return 1

    command = [sys.executable, "-m", "pytest", str(TESTS_DIR), "-q", *args]
    print("Executando:", " ".join(command))
    return subprocess.run(command, cwd=PROJECT_ROOT, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())
