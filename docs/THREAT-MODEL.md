# Modelo de ameaça — ManoelVictorD (perfil)

Repositório do perfil do GitHub: o `README.md` é a página pública de
Manoel Victor Duarte, e dois scripts Python regeneram, todos os dias,
o card de linguagens (`top-languages.svg`) e a seção "Portfólio de
Inovação Selecionado" do README, a partir da API pública do GitHub.
Não há site, não há backend, não há dado de usuário: o ativo é a
**veracidade do perfil** — um card com números errados ou uma tabela
com links trocados é a primeira coisa que um recrutador ou um cliente
vê.

## Ativos

| Ativo | Por que importa |
|---|---|
| **Veracidade do README** (projetos, links, estatísticas) | É a porta de entrada profissional; conteúdo errado ou link trocado destrói confiança |
| **Card de linguagens** (`top-languages.svg`, gerado por API) | Mostra a distribuição real de código; um SVG corrompido ou com dado errado é visível no perfil |
| **GITHUB_TOKEN nos workflows** | O token do `github-actions[bot]` escreve no branch do bot (`bot/update-languages-card`, commit do card e do README) e no branch `output` (snake); a entrada no `main` é só via PR mesclada após os status checks obrigatórios — se vazar ou for mal usado, qualquer um com ele escreve no perfil (via PR, ainda sob os checks) |
| **Branch `output`** (SVG do snake) | O workflow publica ali; conteúdo trocado aparece no README como imagem |

## Atacantes e vetores

| Atacante / vetor | O que pode fazer | Controle |
|---|---|---|
| **Nome de linguagem hostil na API** (linguagem com `<`, `&`, `"` ou quebra de linha) | O `generate-languages-card.py` interpolava o nome direto no SVG (`<text>...{lang}</text>`): um nome malicioso quebra o XML ou injeta marcação — e SVG renderizado no navegador pode executar script | **Corrigido (2026-12-07, teste adversário A21):** o nome passa por `xml.sax.saxutils.escape()` antes de entrar no SVG. Os nomes vêm do Linguist (conjunto fechado), mas o código não confia nisso. Vetor verificado com linguagem fictícia hostil |
| **Descrição de repositório hostil na API** (com `\|`, quebra de linha, `](url)` ou HTML) | O `generate-portfolio-section.py` interpolava a descrição direto na célula da tabela Markdown (`\| ... \| {desc} \|`): um `\|` quebra a tabela, uma quebra de linha quebra a linha, um `[texto](url)` injeta um link clicável na descrição | **Corrigido (2026-12-07, teste adversário A21):** a descrição e o nome passam por `_celula_segura()` antes de entrar na tabela (`\|` vira `\|` escapado, quebras de linha viram espaço, `[` vira `\[` — o GitHub renderiza `\[` como `[` literal). O link da API passa por `_link_seguro()` na fronteira (só `https://github.com/`, o resto cai no fallback do perfil). Os links curados (LinkedIn, Hotmart) são constantes do arquivo e não passam pelo validador — ver teste adversário |
| **Resposta da API malformada ou hostil** (`languages_url` ausente, `nbytes` não numérico, `repos` não sendo lista) | O script quebra no meio e escreve arquivo parcial — ou não escreve nada | Fail-closed por desenho: qualquer exceção antes da escrita sai sem escrever (`SystemExit` / `return 1`); o SVG/README antigo permanece. `int(nbytes)` levanta `ValueError` em vez de escrever lixo |
| **Token com permissão demais** (Scorecard `TokenPermissionsID` ×5) | Um workflow comprometido (ex.: action terceira) com token amplo escreve em mais lugares que o necessário | **Corrigido (2026-12-07):** top-level `permissions: {}` (deny-by-default) nos 4 workflows + permissões mínimas por job (`contents: read`, `security-events: write` só no CodeQL, `contents: write` só nos 2 jobs que commitam). Exceção documentada: o job `update` PRECISA de `contents: write` e de credencial persistida no checkout, porque ele mesmo faz `git push` do branch do bot (ver zizmor abaixo); desde 09/12 ele também precisa de `pull-requests: write` para abrir a PR e tentar o merge. O `actions: write` chegou a existir no job para disparar os checks via `workflow_dispatch`, mas foi removido em 09/12: o dispatch não serve para a PR (os check runs não entram no rollup — ver §Correção da auditoria dupla 09/12) |
| **Workflow injection** (texto não confiável interpolado em `run:`) | Nenhum workflow interpola evento/PR em `run:` — verificado por grep: os únicos `${{ }}` são `github.repository_owner` (dado confiável, do próprio repo) e `secrets.GITHUB_TOKEN` em `env:` |
| **Action terceira comprometida** (`Platane/snk`, `crazy-max/ghaction-github-pages`) | Código de terceiro roda com o token do job | Ambas fixadas por SHA completo (não por tag); `actions.lock` verificado no CI (A34); permissões mínimas por job limitam o estrago |
| **Push direto no main sem CI** | Código sem revisão e sem checks entra no main | Branch protection no `main` com **status checks obrigatórios** (habilitado em 2026-12-07 — ver §A15): `CodeQL (Python)`, `Varredura de segredos (gitleaks)`, `Scorecard analysis`, `generate` (snake) e `Verificar actions.lock`. **Desde 09/12 o próprio bot não empurra mais direto no main:** o push direto do job `update` foi rejeitado em 08/12 (run 48119393657, "6 of 6 required status checks are expected") e a entrega passou a ser via PR (`bot/update-languages-card` → merge manual com bypass, ou por PAT — ver §Correção da auditoria dupla 09/12: o merge automático pelo `GITHUB_TOKEN` é inviável, porque os checks da PR do bot não entram no rollup sem aprovação). O job `update` NÃO é obrigatório como check (ele só roda em agenda e quando `scripts/` muda, então nem todo push o tem) — mas o conteúdo que ele gera só entra no main por PR mesclada. `enforce_admins: false` — o dono (admin) mantém bypass para os pushes via API, que são o fluxo de publicação deste projeto; a proteção vale contra deleção/force-push e contra colaboradores não-admin |
| **Segredo vazado no repo** | Não há segredo no repo (só o `GITHUB_TOKEN` efêmero dos workflows) | Gitleaks com histórico completo no CI (bloqueante); push protection habilitado |

## OSSF Scorecard

- Alertas abertos no code scanning (2026-12-07, antes da correção):
  `TokenPermissionsID` ×5, `LicenseID`, `FuzzingID`,
  `CodeReviewID`, `CIIBestPracticesID`.
- Após a correção desta passada (re-verificação após o push):
  - `TokenPermissionsID` ×5 — **corrigido** (permissões mínimas por
    job + top-level vazio). Confirmado fechado na verificação ao vivo
    de 09/12 (não há mais alerta aberto desse tipo).
  - `TokenPermissionsID` — **novo lote, Scorecard v5.2.1 (10/12/2026,
    re-auditoria 11/12/2026, passada 2):** 3 alertas novos. #11
    (`pre-commit.yml`, sem `permissions:` de nível superior) —
    **corrigido nesta passada** (top-level `permissions: contents: read`
    adicionado). #10 (`update-languages-card.yml:66`) e #1
    (`snake.yml:32`), ambos “jobLevel `contents` permission set to
    `write`”, score 9 — **por desenho, sem correção possível sem quebrar
    a função:** os dois jobs PRECISAM de `contents: write` (o `generate`
    publica o SVG no branch `output`; o `update` commita o card de
    linguagens) e o top-level já é `permissions: {}` (deny-by-default) —
    o mínimo privilégio já está aplicado; o Scorecard penaliza qualquer
    `write` em job, mesmo mínimo e necessário. Alertas deixados abertos
    (não dispensados) com este registro.
  - `LicenseID` — **corrigido** (`LICENSE` MIT na raiz). Confirmado
    fechado na verificação ao vivo de 09/12.
  - `FuzzingID` — **por desenho**: não há o que fuzzar (os scripts
    só leem JSON da API e escrevem texto; não há parser de entrada
    não confiável).
  - `CodeReviewID` — **por desenho**: repositório de um único
    mantenedor; desde 09/12 as mudanças do bot entram por PR (ver
    §Correção da auditoria dupla — 2026-12-09), mas a PR é mesclada
    automaticamente após os status checks — não há segundo revisor
    humano, por decisão de automação do dono.
  - `CIIBestPracticesID` — **por desenho**: exige cadastro manual no
    OpenSSF Best Practices (badge). Processo externo, não defeito do
    código.
- O Scorecard é somente leitura (medição, não portão).

## A15 — branch protection com status checks obrigatórios

- Antes: proteção existia, mas `required_status_checks: false`.
- Depois (2026-12-07): `required_status_checks` habilitado com
  `strict: true` e os contextos que rodam em todo push no `main`
  (verificados no HEAD `6bbbe8a` via API antes de habilitar):
  `CodeQL (Python)`, `Varredura de segredos (gitleaks)`,
  `Scorecard analysis`, `generate`, `Verificar actions.lock`.
- O job `update` fica fora da lista de propósito: ele só é
  disparado em agenda (todo dia 06:00 UTC) e quando `scripts/` muda.
- 2026-12-09: `scorecard.yml` e `snake.yml` ganharam gatilho
  `pull_request` (só para PR do próprio repositório — em PR de fork
  o job é pulado, porque o token é somente leitura e o upload do
  SARIF / o push para o branch `output` falharia). Sem isso, os
  checks `Scorecard analysis` e `generate` nunca reportariam numa PR
  e nenhuma PR poderia ser mesclada — o que travava a entrega do
  card via PR (ver §Correção da auditoria dupla — 2026-12-09).

## zizmor (auditoria de workflows, A34)

- Primeira execução: 2026-12-07, `zizmor 1.33.1`, sobre
  `.github/workflows/` (modo offline).
- Achados e correção:
  - `artipacked` (médio, 4 ocorrências): checkouts sem
    `persist-credentials: false` — **corrigido** em 3 dos 4
    workflows. **Exceção documentada:** o
    `update-languages-card.yml` PRECISA da credencial persistida: o
    job termina com `git push` do branch do bot usando o token do
    checkout. Sem persistência, o push falha com 403. O risco é
    aceito e limitado: o job só roda código do próprio repositório
    (2 scripts Python revisados), não há `upload-artifact` nem
    action terceira no job, e o token tem só `contents: write` +
    `pull-requests: write` + `actions: write` (esta última para
    disparar os checks via `workflow_dispatch`). Desde 09/12 o push vai para o branch do
    bot, nunca direto no main — o risco é menor que antes (o main
    só recebe o conteúdo depois dos status checks da PR).
- Após as correções, nova execução do zizmor: **1 achado restante
  (a exceção documentada acima)**, 0 achado corrigível.

## O que este projeto NÃO protege (fora de escopo, declarado)

- **A API do GitHub**: se a API devolver dado errado, o card e a
  tabela refletem o dado errado — os scripts não têm fonte
  independente para conferir. A defesa é a validação de forma (tipos,
  fail-closed) e o fato de que a fonte é o próprio GitHub do dono.
- **O perfil do GitHub em si**: configurações da conta, 2FA e
  sessões são responsabilidade do dono, fora do repositório.

## Controles resumidos

Repo de conteúdo · sem backend · sem segredo · sem dado pessoal ·
fail-closed (nunca escreve arquivo parcial) · nomes de linguagem
escapados no SVG · descrições sanitizadas na tabela Markdown ·
permissões mínimas por job + top-level vazio · Gitleaks + CodeQL
`security-extended` + Scorecard no CI · actions fixadas por SHA +
`actions.lock` verificado no CI · branch protection com status
checks obrigatórios · entrega do card de linguagens via PR (desde
09/12) · zizmor com só a exceção documentada.

## Correção da auditoria de baseline v2.3 — 2026-12-07

- **A34 (`actions.lock`) — corrigido:** `.github/workflows/actions.lock`
  gerado a partir dos 4 workflows + job `lockfile` no workflow
  `.github/workflows/lockfile.yml` (`gh actions-lock --verify`,
  bloqueante). O perfil não tem `ci.yml`; o job vive num workflow
  próprio para não misturar com o CodeQL.
- **A23 (TokenPermissions ×5) — corrigido:** ver §Atacantes e vetores.
- **A15 parcial — corrigido:** status checks obrigatórios habilitados
  (ver §A15).
- **Licença MIT — corrigido:** `LICENSE` (MIT, 2026, Manoel Victor
  Duarte) na raiz — mesmo padrão dos demais repositórios.
- **THREAT-MODEL.md — corrigido:** este documento (não existia).
- **A21 (teste adversário) — corrigido:** `docs/TESTE-ADVERSARIO.md`
  com os vetores tentados e o resultado de cada um + testes
  executáveis em `tests/test_adversario.py` (stdlib, sem dependência
  externa). Dois vetores encontraram falha real e foram corrigidos
  antes do push (SVG e tabela Markdown — ver tabela acima).
- **A26 (plano de incidente) — corrigido:** `docs/INCIDENT-RESPONSE.md`.
- **A25 (SBOM) — N/A justificado:** o repositório não tem dependência
  de pacote (os scripts são só stdlib; não há `package.json`,
  `requirements.txt` nem `Dockerfile`) e não publica artefato — não
  há lista de materiais a gerar. O que existe de supply chain são as
  Actions (fixadas por SHA + `actions.lock`) e as 2 actions de
  terceiros (fixadas por SHA), cobertas pelo job `lockfile`.

## Itens da baseline N/A neste repositório (auditoria dupla 09/12/2026)

A passada 1 listou como gaps itens que não se aplicam a um repositório
só de README + 2 scripts em stdlib. Não inventar CI completo para
este repo — o que existe cobre o que há para cobrir:

- **Sem `.github/workflows/ci.yml` — N/A:** não há um "CI" a
  consolidar; os jobs vivem em workflows próprios por camada
  (`test.yml`, `codeql.yml`, `lockfile.yml`, `scorecard.yml`,
  `snake.yml`, `update-languages-card.yml`). Criar um `ci.yml` seria
  só renomear arquivos.
- **Sem auditoria de dependências (`npm audit` / dependency-review)
  — N/A:** não há `package.json`, `requirements.txt` nem dependência
  de pacote (os scripts são só stdlib). Não há manifesto para auditar
  nem PR que toque em dependência. A supply chain que existe são as
  Actions — fixadas por SHA e travadas pelo `actions.lock` (job
  `lockfile`, bloqueante).
- **Sem Trivy — N/A:** não há imagem Docker, não há dependência e
  não há artefato publicado para varrer. O conteúdo do repositório já
  é inventariado pela SBOM (job `sbom` em `test.yml`, Syft +
  CycloneDX, artefato com retenção de 90 dias) — a nota de 07/12 que
  dizia "SBOM N/A" está desatualizada: a SBOM existe e roda.
- **Sem job de console (A39) — N/A:** não há site nem GitHub Pages
  neste repo (a API devolve 404 para Pages). Não há console de
  navegador a verificar.
- **README com poucos marcadores pt-BR — falso positivo da métrica:**
  verificado em 09/12 lendo o README inteiro (19.852 caracteres): o
  conteúdo já é pt-BR do início ao fim (introdução, "Ecossistema",
  "Portfólio de Inovação Selecionado", "Histórico de Contribuições",
  "Conecte-se", "Próximos passos"); o contador da passada 1 mede só
  os primeiros 4.000 caracteres, dominados por badges e HTML. Nenhuma
  mudança feita — não há o que reforçar sem descaracterizar o perfil.

## Correção da auditoria dupla — 2026-12-09

- **Workflow `Atualizar card de linguagens e portfólio` com FAILURE
  no HEAD `d370ec8` (run 48119393657, 08/12 17:31 UTC) — corrigido:**
  os scripts rodaram bem (card gerado, README atualizado com 40
  projetos), mas o `git push` final foi rejeitado pelo GitHub —
  "GH006: Protected branch update failed ... 6 of 6 required status
  checks are expected". Causa raiz: o main é protegido com status
  checks obrigatórios e o `GITHUB_TOKEN` do bot não tem bypass, então
  nenhum push direto do workflow passa mais. Correção: o workflow
  agora entrega via PR — commita no branch `bot/update-languages-card`,
  abre (ou atualiza) a PR, aguarda todos os checks com
  `gh pr checks --watch --fail-fast` e mescla com squash
  (`--delete-branch`); sem mudança no card nem no README, nenhuma PR
  é aberta. Para a PR poder ser mesclada, `scorecard.yml` e
  `snake.yml` ganharam gatilho `pull_request` (só PR do próprio repo)
  — antes, os checks `Scorecard analysis` e `generate` nunca
  reportariam numa PR. **Primeira verificação (09/12):** a execução
  manual abriu a PR #9, mas o passo de espera falhou — "no checks
  reported on the 'bot/update-languages-card' branch": PRs abertas
  pelo `GITHUB_TOKEN` não disparam workflows (regra do GitHub — só
  `workflow_dispatch` e `repository_dispatch` escapam), então nenhum
  dos 6 checks obrigatórios jamais apareceria na PR. Correção da
  correção: o workflow dispara os 5 workflows de checks (`test`,
  `codeql`, `lockfile`, `scorecard`, `snake`) via `workflow_dispatch`
  no branch do bot, e os 4 que não tinham o gatilho o ganharam
  (`test.yml`, `codeql.yml`, `lockfile.yml`, `scorecard.yml` —
  `snake.yml` já tinha). Mecanismo validado em 09/12 com dispatch
  manual do `snake.yml` no branch do bot: o check `generate`
  apareceu no HEAD da PR e passou. **Segunda verificação (09/12):**
  o passo de PR falhou no push — "(stale info)": o
  `--force-with-lease` exige o ref remoto local, e o checkout raso
  não o tinha. Correção: fetch do branch do bot antes do push (só se
  o branch existir no remoto). **Terceira verificação (09/12):** o
  dispatch dos checks falhou com 403 "Resource not accessible by
  integration": criar um evento `workflow_dispatch` exige a permissão
  `actions: write`, que o job não tinha. Correção: `actions: write`
  no job `update` (permissão mínima, só nesse job, documentada).
  Verificação ponta a ponta (nova execução do workflow, PR mesclada
  por ele mesmo) no relatório da auditoria dupla 09/12.

- **Correção da correção — o dispatch NÃO serve para a PR
  (09/12, runs 48296367414 e 48298484330, verificado ao vivo):** a
  quarta verificação falhou no passo de espera — "no checks reported
  on the 'bot/update-languages-card' branch" — mesmo com 8 check runs
  no commit do HEAD da PR (4 verdes na hora). Diagnóstico: os check
  runs de `workflow_dispatch` caem no commit, mas NÃO entram no
  `statusCheckRollup` da PR (GraphQL: rollup com 3 contextos e estado
  SUCCESS, mas `mergeStateStatus: BLOCKED` — os 5 checks obrigatórios
  restantes continuam ausentes do rollup), então `gh pr checks`
  nunca os vê e o merge fica bloqueado. Além disso o dispatch do
  Scorecard fora do main falha — "Only the default branch main is
  supported" (run 48298484330) — e cria um check duplicado com falha.
  Em compensação, o Scorecard via `pull_request` FUNCIONA (run
  48298481394, aprovada manualmente, SUCCESS): o gatilho
  `pull_request` em `scorecard.yml` e `snake.yml` fica, e dá checks
  reais na PR. As runs nativas de `pull_request` na PR do bot ficam
  como `action_required` (o GitHub exige aprovação para runs de PR
  criada pelo `GITHUB_TOKEN`) — os checks reais só rodam após
  aprovação. **Decisão:** o workflow não dispara mais checks nem
  falha quando o merge não é possível — atualiza a PR, consulta o
  `mergeStateStatus` via GraphQL e só mescla se estiver CLEAN; se
  estiver BLOCKED, sai verde com a PR pronta para revisão manual
  (um clique, com bypass) ou para um PAT. O `actions: write` foi
  removido do job `update` (não é mais necessário). **O que falta do
  Manoel para a automação completa:** um PAT fine-grained (gratuito)
  do GitHub, com permissão de escrita neste repositório, salvo como
  secret do repositório (ex.: `BOT_PAT`) — com ele o workflow volta a
  empurrar direto no main (bypass, como os pushes via API) ou a
  mesclar a PR sozinho. Sem o PAT, a PR fica pronta e o merge é
  manual. Nenhuma credencial foi inventada; nenhum check obrigatório
  foi removido da proteção (o Scorecard continua medição, não portão
  — ver §OSSF Scorecard).

## Canary token (A49) — plantado 11/12/2026

- **URL:** https://canarytokens.com/terms/feedback/static/6xip811symwdziwcjj63li787/contact.php — alerta para victorduarterabelo@gmail.com. Tipo URL (nunca credencial): se a URL for acessada, um alerta vai para o e-mail de monitoramento.
- **Nunca canary do tipo credencial:** tripularia o A1 (Gitleaks) e enfraqueceria a detecção de segredos reais.
