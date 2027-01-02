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
| ESP-18 Documentação/DX | PASSA | `docs/MANUTENCAO.md`, com exemplo executável conferido (suíte, lint e type, regeneração da seção e do card) e saída esperada; `docs/` com produto, matriz de testes, SLO, rollback e resposta a incidente |
| ESP-19 Release/supply chain | PASSA | actions fixadas por SHA com `actions.lock` verificado no CI, SBOM CycloneDX gerada e validada no workflow `test.yml`, dependency review em PR, Scorecard e `docs/ROLLBACK.md` |
| ESP-20 Observabilidade/incidente | PASSA | `docs/SLO.md` e `docs/INCIDENT-RESPONSE.md`; os geradores falham alto sem escrever arquivo quando a API falha, então o card e a seção antigos permanecem e o workflow acusa o erro |
| ESP-21 Dados/ML/IA | N/A, superfície inexistente: sem modelo, sem LLM e sem dado de treino em runtime, os scripts são determinísticos sobre a API pública do GitHub | nenhum card de modelo se aplica |

## Vereditos ESP-08 a ESP-14 (2026-12-24)

Passada de especialistas de 24/12/2026 sobre a superfície real já
descrita acima. A matriz de testes tinha dez camadas em aberto desde
a auditoria quíntupla de 14/12/2026, com dono e prazo vencido; todas
fecharam nesta passada com teste executável no CI, em
`tests/test_camadas_esp14.py`, sem apagar camada sem prova e sem
inventar superfície de servidor que este repositório não tem.

| Departamento | Veredito | Evidência neste repo |
|---|---|---|
| ESP-08 Desktop | N/A, superfície inexistente: sem aplicativo desktop, instalador ou interface nativa; a entrega é o README renderizado pelo GitHub e os geradores em lote | nenhum binário ou pacote desktop se aplica |
| ESP-09 IoT/embarcados | N/A, superfície inexistente: sem firmware, hardware, sensor ou protocolo de dispositivo | nenhuma camada de hardware se aplica |
| ESP-10 Cloud/DevOps/SRE | PASSA | workflows com actions fixadas por SHA e `actions.lock` verificado, permissão vazia no topo com leitura mínima por job, timeout em todo job, concorrência que cancela rodada antiga e geradores que falham sem escrever arquivo parcial; `docs/SLO.md`, `docs/ROLLBACK.md` e `docs/INCIDENT-RESPONSE.md`; caos e observabilidade provados em `tests/test_camadas_esp14.py` |
| ESP-11 Segurança ofensiva | PASSA | bateria adversarial executável em `tests/test_camadas_esp14.py`: variantes de SSRF recusadas antes de qualquer requisição, links perigosos nunca clicáveis, injeção de Markdown e HTML neutralizada, SVG sem elemento script nem atributo de evento; somam-se o fuzz de entradas e a varredura de segredos bloqueantes no CI |
| ESP-12 Segurança defensiva/AppSec | PASSA | CodeQL e Semgrep como SAST no CI, SCA com Dependabot e SBOM, Gitleaks e TruffleHog bloqueantes, token só para a API oficial com redirect que não vaza autorização para outro host, escape de toda entrada vinda da API antes de interpolar em SVG e Markdown |
| ESP-13 Privacidade/LGPD/governança de IA Aplicada | PASSA | `PRIVACY.md` e `docs/THREAT-MODEL.md` com minimização: os geradores leem apenas dados públicos de repositórios via API, não coletam dado pessoal de visitante e não executam modelo; sem dado persistente de usuário, backup e restauração são N/A justificado na matriz |
| ESP-14 QA em todas as camadas | PASSA | `docs/MATRIZ-TESTES.md` sem nenhum GAP aberto em 24/12/2026: carga, estresse, soak, spike, pentest, compatibilidade, migração e dados, caos e resiliência, observabilidade e i18n fechados com 19 testes executáveis novos sobre os geradores, suíte completa rodando a cada push e PR no CI |
- Correção da varredura semanal de 28/12/2026 (frente B): exemplo executável dos scripts geradores do perfil adicionado ao README, com comandos conferidos nos arquivos e no workflow; detector de sinais de padrão de IA rerodado onde aplicável, design e conteúdo aprovado preservados.

## ESP-08 a ESP-14 em 2027-01-02, perfil ManoelVictorD

Base conferida antes da edicao: d3b53f1fc2e94aa65b4acda5874fabf090a7820f. Este repo
e a vitrine do perfil; a passada conferiu o que a vitrine expoe e o
que os scripts dela decidem.

- ESP-08: N/A nomeado. Nao ha aplicativo desktop nem download
  iniciado por pagina neste repo.
- ESP-09: N/A nomeado. Nenhum dispositivo e entregue ou gerenciado
  a partir do perfil.
- ESP-10: N/A nomeado. Sem servico proprio nem pagina publicada por
  este repo; quem serve o README e o GitHub, e degradacao da
  plataforma nao e desenhada aqui.
- ESP-11: N/A nomeado. Nenhuma conta ou sessao e emitida pelos
  scripts do perfil.
- ESP-12: PASSA. Scripts em Python da biblioteca padrao, sem pacote
  de terceiro em execucao; actions do CI presas no actions.lock e
  dependabot ativo para o que existe de dependencia.
- ESP-13: N/A nomeado. O conteudo e do proprio titular do perfil,
  publicado por ele; nao ha tratamento de dado pessoal de terceiro.
- ESP-14: PASSA. tests/test_esp08_14_2027_01_02.py executa violacoes
  com texto limpo, mencao proibida e a URL permitida com a chave
  ligada e desligada, inventario no docstring.
