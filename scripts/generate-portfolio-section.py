#!/usr/bin/env python3
"""Regenera a seção "Portfólio de Inovação Selecionado" do README.md.

Mescla a lista curada (projetos sem repositório público + e-book) com os
repositórios públicos de ManoelVictorD (via GitHub API) e reescreve a
seção — como tabela, para o texto ficar alinhado — entre os marcadores
<!-- PORTFOLIO:START --> e <!-- PORTFOLIO:END -->.
Se a API falhar, sai sem escrever nada (o README antigo permanece).
Uso: python scripts/generate-portfolio-section.py [caminho-do-README]
"""
import json
import os
import sys
import urllib.request
from collections.abc import Iterable
from typing import Any

USERNAME = "ManoelVictorD"
START = "<!-- PORTFOLIO:START -->"
END = "<!-- PORTFOLIO:END -->"

# Projetos curados — mantidos exatamente como estão no README.
CURATED = [
    ("Pulse360 Strategic Intelligence", "https://www.linkedin.com/in/manoelvictorduarte/",
     "Ecossistema preditivo para governança de dados, unindo IA e BI para antecipar gargalos operacionais."),
    ("Bot de Trading LSTM", "https://github.com/ManoelVictorD/meu-bot-de-trading",
     "Automação financeira baseada em Redes Neurais Recorrentes (RNN) para análise de séries temporais."),
    ("IA Diagnostic", "https://www.linkedin.com/in/manoelvictorduarte/",
     "Uso de Redes Convolucionais (PyTorch) para auxílio ao diagnóstico médico por imagem."),
    ("Guardião Digital", "https://www.linkedin.com/in/manoelvictorduarte/",
     "Plataforma Full-Stack para análise preditiva de ameaças e vulnerabilidades cibernéticas."),
    ("TalentPulse AI", "https://github.com/ManoelVictorD/talent-pulse-ai",
     "Web Scraping e análise de competitividade no mercado de TI para mapeamento de tendências."),
    ("IA - O Futuro é Agora", "https://hotm.art/S5UQdwQR",
     "Livro sobre Prompt Engineering e UX aplicada à IA Generativa."),
]

# Repositórios que não são projetos a listar (o próprio repositório do perfil).
EXCLUDE = {"ManoelVictorD"}
# Repositórios já cobertos pela lista curada (não duplicar).
CURATED_REPOS = {"meu-bot-de-trading", "talent-pulse-ai"}
# Descrição de reserva para repositórios que ainda não têm descrição no GitHub
# (a descrição da API, quando existir, sempre tem precedência).
FALLBACK_DESC = {
    "site-lafaiat": "Site institucional da L'Afaiat — confecção private label, Jundiaí-SP.",
    "meu-portfolio": "Portfólio pessoal — vitrine de projetos.",
}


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


def _celula_segura(texto: Any) -> str:
    """Higieniza um valor para uma célula da tabela Markdown.

    A descrição (e o nome) do repositório vêm da API do GitHub e são
    interpolados na tabela do README: um ``|`` criaria uma coluna
    extra, uma quebra de linha criaria uma linha extra e um
    ``[texto](url)`` injetaria um link clicável na descrição. A
    célula vira uma linha só, com ``|`` escapado (``\\|``) e ``[``
    escapado (``\\[`` — o GitHub renderiza ``\\[`` como ``[``
    literal, então o texto exibido continua o mesmo).
    """
    limpo = (
        str(texto or "")
        .replace("\r\n", " ")
        .replace("\r", " ")
        .replace("\n", " ")
        # Marcadores da seção: uma descrição com o marcador de fim
        # encerrava a seção mais cedo e a rodada seguinte APAGAVA tudo
        # o que vinha depois no README. O comentário HTML é quebrado.
        .replace("<!--", "< !--")
        # HTML cru (<img onerror=...>) vira texto: o GitHub até sanitiza,
        # mas a célula não pode carregar marcação de quem descreveu o repo.
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("|", "\\|")
        .replace("[", "\\[")
    )
    return limpo


def _link_seguro(link: Any) -> str:
    """O link do repositório vem da API (o GitHub sempre gera
    ``https://github.com/...``). Se vier qualquer outra coisa —
    esquema estranho, espaço, ``)`` que quebraria a sintaxe
    ``[nome](link)`` — cai no fallback do perfil, nunca no texto
    do usuário."""
    link = str(link or "").strip()
    if not link.startswith("https://github.com/"):
        return "https://github.com/ManoelVictorD"
    # `|` quebra a tabela, `\` escapa o caractere seguinte e controle
    # (incl. quebra de linha) quebra a linha da tabela.
    if any(c in link for c in (" ", ")", "]", '"', "'", "|", "\\", "<", ">", "`")):
        return "https://github.com/ManoelVictorD"
    if any(ord(c) < 0x20 or ord(c) == 0x7F for c in link):
        return "https://github.com/ManoelVictorD"
    return link


def _link_tabela_seguro(link: Any) -> str:
    """Validação do link na montagem da tabela (defesa em profundidade).

    As linhas curadas apontam para fora do GitHub (LinkedIn, Hotmart),
    então aqui a regra é: só https, sem userinfo e sem nenhum caractere
    que quebre a sintaxe `[nome](link)` ou a tabela. Quem chamar
    `montar_tabela` com `javascript:...` não injeta link clicável —
    antes, a validação dependia 100% do chamador.
    """
    link = str(link or "").strip()
    if not link.startswith("https://"):
        return "https://github.com/ManoelVictorD"
    resto = link[len("https://"):]
    host = resto.split("/", 1)[0]
    if not host or "@" in host or "." not in host:
        return "https://github.com/ManoelVictorD"
    if any(c in link for c in (" ", ")", "]", '"', "'", "|", "\\", "<", ">", "`")):
        return "https://github.com/ManoelVictorD"
    if any(ord(c) < 0x20 or ord(c) == 0x7F for c in link):
        return "https://github.com/ManoelVictorD"
    return link


def montar_tabela(rows: Iterable[tuple[Any, Any, Any]]) -> str:
    """Monta a seção do portfólio (marcadores + tabela Markdown).

    Os links das linhas curadas são constantes do arquivo (confiáveis);
    os links vindos da API já passam por ``_link_seguro`` no ``main``
    antes de chegar aqui — a tabela só higieniza nome e descrição.
    """
    table = ["| Projeto | Descrição |", "|---|---|"]
    for name, link, desc in rows:
        table.append(
            f"| [{_celula_segura(name)}]({_link_tabela_seguro(link)}) | {_celula_segura(desc)} |"
        )
    return "\n".join([START] + table + [END])


def prettify(name: Any) -> str:
    return " ".join(
        w.capitalize() for w in str(name or "").replace("_", "-").split("-") if w
    )


def fetch_repos() -> list[Any]:
    # Paginação: a API devolve no máximo 100 itens por página. Percorre
    # todas as páginas (page=1, 2, ...) até uma página trazer menos de
    # 100 itens — assim nenhum repositório público fica de fora da
    # tabela, mesmo com centenas de projetos. Teto de segurança: 50
    # páginas (5.000 repos).
    repos = []
    page = 1
    while page <= 50:
        url = (f"https://api.github.com/users/{USERNAME}/repos"
               f"?per_page=100&type=public&page={page}")
        # S310: URL montada aqui, sempre https://api.github.com/.
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",  # noqa: S310
                                                  "User-Agent": "portfolio-section-generator"})
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        opener = urllib.request.build_opener(_RedirectSemVazarToken())
        with opener.open(req, timeout=30) as resp:
            page_repos = json.load(resp)
        repos.extend(page_repos)
        if len(page_repos) < 100:
            break
        page += 1
    return repos


def main() -> int:
    readme = sys.argv[1] if len(sys.argv) > 1 else "README.md"
    try:
        repos = fetch_repos()
    except Exception as e:
        print(f"ERRO ao buscar repositórios na API do GitHub: {e}", file=sys.stderr)
        print("Nada foi alterado (o README antigo permanece).", file=sys.stderr)
        return 1
    rows = [(name, link, desc) for name, link, desc in CURATED]
    new_repos = []
    for r in repos:
        name = r.get("name", "")
        if name in EXCLUDE or name in CURATED_REPOS or r.get("fork"):
            continue
        desc = (r.get("description") or "").strip() or FALLBACK_DESC.get(name, "—")
        new_repos.append((prettify(name), r.get("html_url", ""), desc, r.get("created_at", "")))
    new_repos.sort(key=lambda x: x[3], reverse=True)  # mais recentes primeiro
    for name, link, desc, _ in new_repos:
        # O link vem da API: valida na fronteira (ver _link_seguro) —
        # nunca o texto do usuário chega à sintaxe [nome](link).
        rows.append((name, _link_seguro(link), desc))
    section = montar_tabela(rows)
    try:
        text = open(readme, encoding="utf-8").read()
    except FileNotFoundError:
        print(f"ERRO: {readme} não encontrado.", file=sys.stderr)
        return 1
    if START not in text or END not in text or text.index(END) < text.index(START):
        print(f"ERRO: marcadores {START} / {END} não encontrados (ou fora de ordem) no README.", file=sys.stderr)
        return 1
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    new_text = before + section + after
    if new_text != text:
        open(readme, "w", encoding="utf-8").write(new_text)
        print(f"README atualizado: {len(rows)} projetos na seção ({len(new_repos)} novos via API).")
    else:
        print("Nenhuma mudança na seção de portfólio.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
