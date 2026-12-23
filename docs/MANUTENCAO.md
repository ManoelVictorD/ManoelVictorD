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

## Alimentação automática da seção de projetos

A seção "Portfólio de projetos" do README lista os projetos curados e
todos os repositórios públicos (exceto este perfil e forks), do mais
recente para o mais antigo. Todo projeto novo entra sozinho, em duas
camadas:

1. Workflow diário `update-languages-card.yml` (03:00 BRT): regenera
   a seção e o card, abre PR do branch do bot, aprova as runs nativas
   da PR, aguarda os checks obrigatórios e mescla com squash — só se
   o diff for apenas `README.md` e/ou `top-languages.svg`. A
   configuração do repo permite ao Actions criar/aprovar PR
   (`can_approve_pull_request_reviews=true`, padrão `read` mantido);
   a proteção do `main` e os checks obrigatórios seguem intactos.
2. Rotina diária da operação (03:40 BRT): confere mecanicamente o
   título exato e que nenhum repositório público ficou fora da lista
   (faltando = 0); se algo faltar, regenera com
   `scripts/generate-portfolio-section.py` e publica somente neste
   repositório, com dry-run antes.

O repositório `meu-portfolio` tem o mesmo desenho: snapshot
`data/repos.json` regenerado todo dia por workflow próprio, com PR,
checks obrigatórios e merge automático; o site exibe todos os
projetos a partir desse snapshot.
