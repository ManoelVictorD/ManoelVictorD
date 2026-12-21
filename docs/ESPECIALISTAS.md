# Especialistas por disciplina (ESP-01–21)

Rotação de especialistas aplicada a todos os repositórios públicos:
produto, arquitetura, UX/UI, front-end, back-end/API, dados/BI,
mobile/PWA, desktop, IoT/embarcados, cloud/SRE, ofensiva, AppSec,
LGPD/IA Aplicada, QA, performance, acessibilidade, código limpo,
documentação/DX, release/supply chain, observabilidade e dados/ML.
Elevação identificada é aplicada e verificada na mesma passada;
N/A só por superfície inexistente, justificado por repositório.

## Atualização ESP-12 (2026-12-21): Semgrep como segunda SAST

O Semgrep entrou no CI como segunda ferramenta de SAST ao lado do
CodeQL, no molde da frota: `pipx install semgrep==1.188.0` e
`semgrep scan --config auto --severity ERROR --error` com SARIF
enviado ao code scanning. Achado de severidade ERROR reprova o job.
Regras gratuitas do registro público, sem conta paga. Evidência: job
`semgrep` no workflow e CI verde no HEAD desta atualização.

## Vereditos ESP-15 a ESP-21 (2026-12-21)

Superfície real deste repositório: README de perfil renderizado pelo
GitHub, três scripts Python de biblioteca padrão que geram a seção de
projetos e o card de linguagens, e os workflows que os executam. Sem
interface própria, sem API servida e sem modelo em runtime. A
varredura semanal de 2026-12-21 reprovou ESP-17 (scripts sem gate de
lint e type evidenciado) e ESP-18 (README sem exemplo executável e
este arquivo sem vereditos); as duas correções foram aplicadas na
mesma passada e estão registradas abaixo.

| Departamento | Veredito | Evidência neste repo |
|---|---|---|
| ESP-15 Performance | N/A, superfície inexistente: sem página ou API servida por este repo, o README é renderizado pelo GitHub e os scripts rodam em lote diário | nenhum orçamento de página se aplica; o custo dos geradores é uma chamada paginada à API do GitHub por execução |
| ESP-16 Acessibilidade | N/A, superfície inexistente: sem interface própria, a renderização e a navegação são do GitHub | texto do README em Markdown com títulos e links descritivos |
| ESP-17 Código limpo/higiene | PASSA | job `lint-type` no workflow `test.yml`: ruff 0.12.3 com `ruff.toml` (regras E9, F, B, S, UP) sobre `scripts/` e `tests/`, mypy 1.20.2 com `mypy.ini` (`disallow_untyped_defs`) sobre `scripts/`; os três scripts têm anotações de tipo e no máximo 237 linhas cada; gate conferido localmente e no CI do HEAD desta correção |
| ESP-18 Documentação/DX | PASSA | README, seção Como usar, com exemplo executável conferido (suíte, lint e type, regeneração da seção e do card) e saída esperada; `docs/` com produto, matriz de testes, SLO, rollback e resposta a incidente |
| ESP-19 Release/supply chain | PASSA | actions fixadas por SHA com `actions.lock` verificado no CI, SBOM CycloneDX gerada e validada no workflow `test.yml`, dependency review em PR, Scorecard e `docs/ROLLBACK.md` |
| ESP-20 Observabilidade/incidente | PASSA | `docs/SLO.md` e `docs/INCIDENT-RESPONSE.md`; os geradores falham alto sem escrever arquivo quando a API falha, então o card e a seção antigos permanecem e o workflow acusa o erro |
| ESP-21 Dados/ML/IA | N/A, superfície inexistente: sem modelo, sem LLM e sem dado de treino em runtime, os scripts são determinísticos sobre a API pública do GitHub | nenhum card de modelo se aplica |
