# Manutenção do perfil

Documentação técnica para quem mantém este repositório. A página principal do perfil é a vitrine pública; instruções operacionais ficam aqui.

## Como usar (manutenção)

Este repositório é o perfil: o README do perfil e os cards são gerados
pelos scripts em `scripts/` (só biblioteca padrão do Python 3.12, sem
dependências para instalar). Exemplo executável, a partir da raiz do
repositório clonado:

```bash
# 1. Suíte de testes (não precisa de rede nem de token)
python3 -m unittest discover -s tests
# Saída esperada: Ran 34 tests ... OK

# 2. Lint e type dos scripts, o mesmo gate do CI
pipx install ruff==0.12.3 && ruff check scripts tests
pipx install mypy==1.20.2 && mypy scripts
# Saída esperada: All checks passed! / Success: no issues found

# 3. Regenerar a seção de projetos deste README via API do GitHub
#    (GITHUB_TOKEN é opcional, só eleva o limite da API; sem rede o
#    script sai com erro e não altera o README)
python3 scripts/generate-portfolio-section.py README.md

# 4. Regenerar o card de linguagens (top-languages.svg)
python3 scripts/generate-languages-card.py
```

Contribuição: veja `CONTRIBUTING.md`. Vereditos por disciplina em
`docs/ESPECIALISTAS.md`.
