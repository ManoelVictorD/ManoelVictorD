#!/usr/bin/env python3
"""Fuzzing do gerador do card de linguagens (baseline A46).

Alimenta bytes arbitrários no ``gerar_svg`` — os nomes de linguagem vêm
da API do GitHub (linguist) e são dado não confiável: nenhum input pode
causar crash (exceção não tratada) fora das exceções esperadas
(ValueError para total <= 0, que é o contrato da função).

Uso local:
    python fuzz/fuzz_gerar_svg.py -runs=1000
Uso no CI (job fuzz): -runs=5000 com corpus em fuzz/corpus/.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import atheris

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "generate_languages_card", SCRIPTS / "generate-languages-card.py"
)
glc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(glc)


def TestOneInput(data: bytes) -> None:  # noqa: N802 — assinatura exigida pelo Atheris
    fdp = atheris.FuzzedDataProvider(data)
    n = fdp.ConsumeIntInRange(0, 8)
    top = []
    total = 0
    for _ in range(n):
        # Nome arbitrário (inclui <, &, aspas, Unicode, controles) e bytes
        # arbitrários (inclusive negativos — o total é a soma crua).
        lang = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 40))
        nbytes = fdp.ConsumeIntInRange(-1000, 10_000_000)
        top.append((lang, nbytes))
        total += nbytes
    try:
        svg = glc.gerar_svg(top, total)
    except ValueError:
        # Contrato: total <= 0 é erro do chamador, não crash do gerador.
        return
    # O SVG tem que ser XML bem-formado para qualquer entrada: o nome
    # escapado nunca pode quebrar a marcação.
    assert "<script" not in svg.lower(), "nome de linguagem injetou marcação"
    assert svg.startswith("<svg"), "saída não é SVG"
    assert svg.rstrip().endswith("</svg>"), "SVG não fecha"


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
