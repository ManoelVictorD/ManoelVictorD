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
