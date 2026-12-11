#!/usr/bin/env python3
"""Gera top-languages.svg com a distribuição REAL de código (bytes) dos
repositórios públicos de ManoelVictorD, via GitHub API.
Sem dependências externas (só stdlib). Roda no GitHub Actions diariamente.
Se a API falhar, sai com erro SEM escrever o arquivo (o SVG antigo fica).
"""
import json
import os
import urllib.request
from xml.sax.saxutils import escape as escape_xml

USER = "ManoelVictorD"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "top-languages.svg")

LANG_COLORS = {
    "Python": "#3572A5",
    "CSS": "#663399",
    "HTML": "#e34c26",
    "JavaScript": "#f1e05a",
    "PHP": "#4F5D95",
    "Batchfile": "#C1F12E",
    "TypeScript": "#3178C6",
    "Shell": "#89e051",
    "Jupyter Notebook": "#DA5B0B",
}
DEFAULT_COLOR = "#6272a4"

# Tema dracula (igual ao outro card do README)
BG = "#282a36"
BORDER = "#44475a"
TITLE = "#f8f8f2"
MUTED = "#6272a4"
TRACK = "#44475a"


def api_get(url, token):
    req = urllib.request.Request(url, headers={"User-Agent": "manoelvictord-languages-card"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def gerar_svg(top, total):
    """Monta o SVG do card a partir de [(linguagem, bytes)].

    O nome da linguagem vem da API do GitHub (linguist) e é
    interpolado no XML: sem escape, um nome com ``<``, ``&`` ou
    ``"`` quebraria o SVG ou injetaria marcação (o SVG é renderizado
    no README). ``xml.sax.saxutils.escape`` escapa os 3 caracteres
    (``&`` vira ``&amp;`` etc.) — o texto exibido continua igual.

    Defesa (passada 4, 11/12/2026 — A21): ``total <= 0`` dividia por
    zero (o ``main`` já barra, mas a função não pode confiar no
    chamador) e mais de 5 linhas estouravam a altura fixa do SVG
    (``main`` corta em 5; aqui corta de novo).
    """
    if total <= 0:
        raise ValueError("gerar_svg: total de bytes precisa ser positivo")
    top = list(top)[:5]
    rows = []
    y = 48
    for lang, nbytes in top:
        pct = 100.0 * nbytes / total
        color = LANG_COLORS.get(lang, DEFAULT_COLOR)
        bar_w = round(300 * pct / 100.0)
        lang_seguro = escape_xml(lang)
        rows.append(
            f'  <circle cx="26" cy="{y - 4}" r="5" fill="{color}"/>'
            f'<text x="38" y="{y}" fill="{TITLE}" font-size="12">{lang_seguro}</text>'
            f'<text x="320" y="{y}" fill="{TITLE}" font-size="12" text-anchor="end">{pct:.1f}%</text>'
            f'<rect x="20" y="{y + 6}" width="300" height="6" rx="3" fill="{TRACK}"/>'
            f'<rect x="20" y="{y + 6}" width="{bar_w}" height="6" rx="3" fill="{color}"/>'
        )
        y += 26
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="340" height="200" viewBox="0 0 340 200">'
        "<style>* { font-family: 'Segoe UI', Ubuntu, 'Helvetica Neue', Sans-Serif }</style>"
        f'<rect x="1" y="1" width="338" height="198" rx="5" fill="{BG}" stroke="{BORDER}"/>'
        f'<text x="20" y="26" fill="{TITLE}" font-size="13" font-weight="bold">Top Languages by Code</text>'
        + "".join(rows) +
        f'<text x="20" y="192" fill="{MUTED}" font-size="9">via GitHub API &#8226; atualizado diariamente</text>'
        "</svg>\n"
    )


def main():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repos = api_get(f"https://api.github.com/users/{USER}/repos?per_page=100", token)
    totals = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        langs = api_get(repo["languages_url"], token)
        for lang, nbytes in langs.items():
            totals[lang] = totals.get(lang, 0) + int(nbytes)
    total = sum(totals.values())
    if total == 0:
        raise SystemExit("Nenhum byte de código encontrado.")
    top = sorted(totals.items(), key=lambda kv: -kv[1])[:5]

    svg = gerar_svg(top, total)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print("OK -", OUT)
    for lang, nbytes in top:
        print(f"  {lang}: {nbytes} bytes ({100.0 * nbytes / total:.1f}%)")


if __name__ == "__main__":
    main()
