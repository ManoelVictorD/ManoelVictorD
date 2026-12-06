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


def prettify(name):
    return " ".join(w.capitalize() for w in name.replace("_", "-").split("-") if w)


def fetch_repos():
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
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                  "User-Agent": "portfolio-section-generator"})
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(req, timeout=30) as resp:
            page_repos = json.load(resp)
        repos.extend(page_repos)
        if len(page_repos) < 100:
            break
        page += 1
    return repos


def main():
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
        rows.append((name, link, desc))
    table = ["| Projeto | Descrição |", "|---|---|"]
    for name, link, desc in rows:
        table.append(f"| [{name}]({link}) | {desc} |")
    section = "\n".join([START] + table + [END])
    try:
        text = open(readme, encoding="utf-8").read()
    except FileNotFoundError:
        print(f"ERRO: {readme} não encontrado.", file=sys.stderr)
        return 1
    if START not in text or END not in text:
        print(f"ERRO: marcadores {START} / {END} não encontrados no README.", file=sys.stderr)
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
