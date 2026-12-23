#!/usr/bin/env python3
"""Trava de superfície pública reconciliada com o canário A49 (23/12/2026).

Conflito resolvido sem remover nenhum critério: a baseline A49 exige a
URL https do canário plantada no README e no THREAT-MODEL, e a trava de
superfície pública exige a vitrine sem bastidor operacional. A permissão
é estreita: só a URL A49 exata abaixo, uma única vez, no README e no
THREAT-MODEL da raiz. Qualquer outra menção ao domínio do canário, a
URL duplicada, a URL em docs/THREAT-MODEL.md ou os demais padrões de
bastidor continuam reprovando. A URL nunca é acessada: só leitura de
arquivo, sem rede.
"""

import os
import sys

URL_A49 = "https://11qlyozmcwndgwz03i2b98mka.canarytokens.com/"
PADROES_BASTIDOR = ("próximos passos", "## como usar")
# (arquivo, permite a URL A49 exata uma vez)
ARQUIVOS = (
    ("README.md", True),
    ("THREAT-MODEL.md", True),
    ("docs/THREAT-MODEL.md", False),
)


def violacoes(texto: str, *, permitir_url_a49: bool) -> list[str]:
    """Violações de superfície pública em um texto (lista vazia = limpo)."""
    achadas: list[str] = []
    restante = texto
    ocorrencias = texto.count(URL_A49)
    if permitir_url_a49:
        if ocorrencias > 1:
            achadas.append("URL A49 duplicada: só uma ocorrência é permitida")
        restante = texto.replace(URL_A49, "", 1)
    elif ocorrencias:
        achadas.append("URL A49 fora do README/THREAT-MODEL da raiz")
        restante = texto.replace(URL_A49, "")
    if "canarytokens" in restante.lower():
        achadas.append("menção ao domínio do canário fora da URL A49 exata")
    minusculo = restante.lower()
    for padrao in PADROES_BASTIDOR:
        if padrao in minusculo:
            achadas.append(f"bastidor operacional presente: {padrao!r}")
    return achadas


def verificar(raiz: str) -> list[str]:
    """Confere os arquivos da superfície pública a partir da raiz do repo."""
    achadas: list[str] = []
    for rel, permitir in ARQUIVOS:
        caminho = os.path.join(raiz, rel)
        if not os.path.isfile(caminho):
            achadas.append(f"{rel}: arquivo ausente")
            continue
        with open(caminho, encoding="utf-8") as fh:
            texto = fh.read()
        achadas.extend(f"{rel}: {v}" for v in violacoes(texto, permitir_url_a49=permitir))
    if not os.path.isfile(os.path.join(raiz, "docs", "MANUTENCAO.md")):
        achadas.append("docs/MANUTENCAO.md: arquivo ausente")
    return achadas


def main() -> int:
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    achadas = verificar(raiz)
    if achadas:
        for violacao in achadas:
            print(f"::error::{violacao}")
        return 1
    for rel, _permitir in ARQUIVOS:
        print(f"OK: {rel} sem bastidor operacional (só a URL A49 exata, onde plantada)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
