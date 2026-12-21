#!/usr/bin/env python3
"""Gera top-languages.svg com a distribuição REAL de código (bytes) dos
repositórios públicos de ManoelVictorD, via GitHub API.
Sem dependências externas (só stdlib). Roda no GitHub Actions diariamente.
Se a API falhar, sai com erro SEM escrever o arquivo (o SVG antigo fica).
"""
import json
import math
import os
import urllib.request
from typing import Any, Callable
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


class _RedirectSemVazarToken(urllib.request.HTTPRedirectHandler):
    """Redirect não leva o Authorization para outro host (auditoria
    14/12/2026, needs_validation catálogo 6/9): o urllib segue redirect
    mantendo os headers; se a API (ou uma resposta adulterada) redirecionar
    para fora de api.github.com — ou rebaixar https para http — o token
    é removido da requisição redirecionada."""

    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> Any:
        novo = super().redirect_request(req, fp, code, msg, headers, newurl)
        if novo is None:
            return None
        from urllib.parse import urlparse

        origem = urlparse(req.full_url)
        destino = urlparse(newurl)
        if origem.hostname != destino.hostname or (
            origem.scheme == "https" and destino.scheme != "https"
        ):
            novo.headers = {
                k: v for k, v in novo.headers.items() if k.lower() != "authorization"
            }
            novo.unredirected_hdrs = {
                k: v
                for k, v in novo.unredirected_hdrs.items()
                if k.lower() != "authorization"
            }
        return novo


def api_get(url: str, token: str | None) -> Any:
    # O token só sai para a API oficial: `languages_url` vem da resposta
    # da API e, sem esta trava, uma resposta adulterada apontaria o
    # Authorization para um host qualquer.
    if not str(url).startswith("https://api.github.com/"):
        raise ValueError(f"api_get: URL fora da API do GitHub recusada: {url!r}")
    # S310: a URL ja passou pela allowlist https://api.github.com/ acima.
    req = urllib.request.Request(url, headers={"User-Agent": "manoelvictord-languages-card"})  # noqa: S310
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    opener = urllib.request.build_opener(_RedirectSemVazarToken())
    with opener.open(req, timeout=30) as resp:
        return json.load(resp)


def gerar_svg(top: list[tuple[Any, Any]], total: float) -> str:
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
    # total inf/NaN passava pelo `<= 0` (comparação com NaN é falsa) e
    # gerava barra de largura absurda; nbytes negativo/maior que o
    # total idem. Tudo é travado em valores finitos e na faixa 0–100%.
    if not isinstance(total, (int, float)) or not math.isfinite(total) or total <= 0:
        raise ValueError("gerar_svg: total de bytes precisa ser positivo e finito")
    top = list(top)[:5]
    rows = []
    desc_partes = []
    y = 48
    for lang, nbytes in top:
        if not isinstance(nbytes, (int, float)) or not math.isfinite(nbytes):
            nbytes = 0
        nbytes = max(0, min(nbytes, total))
        pct = 100.0 * nbytes / total
        color = LANG_COLORS.get(lang, DEFAULT_COLOR)
        bar_w = round(300 * pct / 100.0)
        # Nome: texto, sem caracteres de controle inválidos em XML
        # (NUL/ESC quebravam o SVG) e cortado para caber no card.
        lang_texto = "".join(
            c for c in str(lang)
            if c in "\t\n\r" or ord(c) >= 0x20
        )[:30]
        lang_seguro = escape_xml(lang_texto)
        desc_partes.append(f"{lang_texto}: {pct:.1f}%")
        rows.append(
            f'  <circle cx="26" cy="{y - 4}" r="5" fill="{color}"/>'
            f'<text x="38" y="{y}" fill="{TITLE}" font-size="12">{lang_seguro}</text>'
            f'<text x="320" y="{y}" fill="{TITLE}" font-size="12" text-anchor="end">{pct:.1f}%</text>'
            f'<rect x="20" y="{y + 6}" width="300" height="6" rx="3" fill="{TRACK}"/>'
            f'<rect x="20" y="{y + 6}" width="{bar_w}" height="6" rx="3" fill="{color}"/>'
        )
        y += 26
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="340" height="200" viewBox="0 0 340 200" role="img" aria-labelledby="titulo-card desc-card">'
        "<title id=\"titulo-card\">Top Languages by Code</title>"
        f'<desc id="desc-card">{escape_xml("; ".join(desc_partes) or "sem dados")}</desc>'
        "<style>* { font-family: 'Segoe UI', Ubuntu, 'Helvetica Neue', Sans-Serif }</style>"
        f'<rect x="1" y="1" width="338" height="198" rx="5" fill="{BG}" stroke="{BORDER}"/>'
        f'<text x="20" y="26" fill="{TITLE}" font-size="13" font-weight="bold">Top Languages by Code</text>'
        + "".join(rows) +
        f'<text x="20" y="192" fill="{MUTED}" font-size="9">via GitHub API &#8226; atualizado diariamente</text>'
        "</svg>\n"
    )


def fetch_repos(token: str | None, buscar: Callable[[str, str | None], Any] | None = None) -> list[Any]:
    """Todos os repos públicos, paginando (auditoria 14/12/2026): sem
    paginação o card ficava silenciosamente incompleto ao passar de 100
    repos. Mesmo padrão de generate-portfolio-section.py: páginas de 100
    até uma página curta, teto de segurança de 50 páginas (5.000 repos)."""
    buscar = buscar or api_get
    repos = []
    page = 1
    while page <= 50:
        url = (
            f"https://api.github.com/users/{USER}/repos"
            f"?per_page=100&type=public&page={page}"
        )
        pagina = buscar(url, token)
        if not isinstance(pagina, list):
            raise SystemExit(
                "Resposta inesperada da API (lista de repos). Nada foi alterado."
            )
        repos.extend(pagina)
        if len(pagina) < 100:
            break
        page += 1
    return repos


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repos = fetch_repos(token)
    totals: dict[str, int] = {}
    for repo in repos:
        if not isinstance(repo, dict) or repo.get("fork"):
            continue
        langs = api_get(repo.get("languages_url", ""), token)
        if not isinstance(langs, dict):
            continue
        for lang, nbytes in langs.items():
            try:
                valor = int(nbytes)
            except (TypeError, ValueError):
                continue
            if valor > 0:
                totals[str(lang)] = totals.get(str(lang), 0) + valor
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
