# THREAT-MODEL — ManoelVictorD

Modelo de ameaças deste repositório (baseline de segurança, seção 1 — vale para todos os projetos). Superfícies e controles detalhados seguem a baseline `seguranca-baseline-projetos.md` do programa; o único controle de detecção publicado é o canário A49 da seção Detecção; os demais controles internos não são descritos na superfície pública.

## Detecção

Canário de detecção (A49), plantado em 23/12/2026: https://11qlyozmcwndgwz03i2b98mka.canarytokens.com/
Tripwire de detecção (web bug): se alguém acessar esse endereço, o alerta
chega ao e-mail do mantenedor. Nunca acessado por nós. A trava
`canary-trava` confere a presença do canário aqui e no `README.md` sem
acessar a URL, e a trava de superfície pública permite só esta URL exata,
uma vez em cada arquivo: qualquer outra menção ao domínio do canário
reprova. Os demais controles de detecção são mantidos fora da superfície
pública deste repositório e nenhum outro identificador de controle
interno é publicado aqui.

## Cobertura por catálogo de ameaças (A57–A64) — 13/12/2026, revisada em 14/12/2026 (frente 1, bloco A)

Fechamento da auditoria integral: cobertura declarada **por catálogo e por
superfície**, nunca absoluta. Catálogos: OWASP Top10 2025/ASVS 5/API 2023/
LLM+Agentic 2026/MCP, MITRE ATT&CK/ATLAS, CWE Top25 2025, NIST CSF2/SSDF/
AI RMF, CIS v8.1, CISA KEV, STRIDE/LINDDUN, SLSA v1.2, LGPD/ANPD.
Superfície deste repo: scripts Python (stdlib) executados em CI com token da API do GitHub que reescrevem README/SVG via PR + documentação pública. Sem site, sem backend, sem login de usuário final.
Nível ASVS (A58): L1 aplicável (estático/sem login). Achado mapeia ASVS+OWASP+CWE.
Evidência automatizada presente: Gitleaks+TruffleHog `--results=verified,unknown` (action injeta `--fail`; repetir a flag quebra o CLI — provado em log 13/12); SBOM CycloneDX em CI; fuzz em CI.
KEV∩inventário (A60): catálogo CISA KEV 2026.12.11 (11/12/2026) × alertas
Dependabot abertos = **0 matches** em 13/12/2026 (alertas abertos: 0).
SLSA (A61): sem release pública binária: N/A registrado (A61); SBOM em CI cobre o inventário. LLM/agente (A59): sem LLM/agente/MCP neste repo: linhas 14–17/36–37 N/A por superfície (A59).
Humano (A63): callback em número conhecido + dupla aprovação para mudança
sensível; voz/vídeo/rosto não autenticam. Resposta (A64): plano em
`INCIDENT-RESPONSE.md`; tabletop simulado registrado em 13/12/2026,
próximo trimestral até 2027-03-13; restore drill onde houver dados
persistentes (ver exceções/gatilhos neste documento, se houver).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 2 | Misconfiguration/headers/CSP | aplicável | Prevenção: único dado externo é a resposta da API do GitHub, tratada como não confiável — `_celula_segura`/`_link_seguro`/`_link_tabela_seguro` (generate-portfolio-section.py) e `escape_xml` no SVG. Detecção: CodeQL (codeql.yml) e zizmor nos workflows. Teste/evidência: tests/test_adversario.py (nome/descrição/link hostis) + fuzz/fuzz_gerar_svg.py no fuzz.yml. |
| 3 | Supply chain/pacote malicioso | aplicável | Prevenção: runtime só stdlib; única dependência é atheris==3.1.0 com hash em fuzz/requirements-fuzz.txt; actions pinadas por SHA com actions.lock. Detecção: job pip-audit bloqueante em test.yml, Dependabot github-actions + pip em /fuzz, Socket (socket.yml), SBOM CycloneDX. Teste/evidência: dependency-review em PR e lockfile.yml verificando o actions.lock. |
| 4 | Injection | aplicável | Prevenção: injeção de Markdown/HTML/SVG a partir de nome/descrição de repo é neutralizada por escape de pipe/colchetes/ângulos, quebra de comentário HTML e validação de esquema/host do link. Detecção: testes adversariais em toda PR. Teste/evidência: TestSecaoDePortfolio e TestCardDeLinguagens em tests/test_adversario.py. |
| 5 | XSS | aplicável | Prevenção: o SVG do card escapa nome de linguagem com xml.sax.saxutils.escape e remove controles inválidos em XML; README não interpola HTML cru da API. Detecção: parse XML no teste. Teste/evidência: test_nome_hostil_e_escapado_e_o_svg_continua_valido. |
| 6 | SSRF | aplicável | Prevenção: `api_get` só aceita prefixo https://api.github.com/ (languages_url adulterada é recusada) e `_RedirectSemVazarToken` remove o Authorization em redirect para outro host ou downgrade https→http, nos dois scripts. Detecção: teste de regressão do handler. Teste/evidência: test_api_get_recusa_host_fora_da_api e test_redirect_para_outro_host_remove_authorization (14/12/2026). |
| 7 | Auth quebrada/credential stuffing | N/A | superfície inexistente neste repo (auth) — nunca por improbabilidade |
| 8 | Phishing/deepfake IA (humano) | aplicável | Prevenção: nenhum canal pede credencial fora do GitHub; SECURITY.md define relato privado e o perfil não distribui binário. Detecção: canário A49 plantado (seção Detecção) e demais controles internos fora da superfície pública. Teste/evidência: trava de superfície pública em push/PR. |
| 9 | Segredo vazado | aplicável | Prevenção: token só via secrets do Actions, nunca no código; permissões top-level `{}` e mínimas por job; persist-credentials: false nos checkouts de leitura. Detecção: Gitleaks + TruffleHog (secret-scan.yml, codeql.yml) e push protection. Teste/evidência: secret-scan agendado e pre-commit com gitleaks (.gitleaks.toml useDefault). |
| 10 | Crypto fraca/JWT | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 11 | Desserialização/upload/path traversal | N/A | superfície inexistente: sem upload nem desserialização de arquivo de terceiro; scripts leem JSON da API e escrevem caminho fixo do repo — nunca por improbabilidade |
| 12 | XXE/zip-slip | N/A | superfície inexistente neste repo (backend/desktop) — nunca por improbabilidade |
| 13 | Rate limit/custo/DoS | aplicável | Prevenção: paginação com teto de 50 páginas/5.000 repos nos dois geradores e timeout de 30 s por chamada — sem laço infinito contra a API. Detecção: falha da API aborta sem escrever (SVG/README antigos ficam). Teste/evidência: test_card_pagina_alem_de_100_repos e test_card_resposta_nao_lista_aborta. |
| 14 | Prompt injection | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 16 | Tool poisoning/memória/RAG | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 17 | Vazamento prompt/PII em LLM | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 19 | CI/CD poisoning/PPE | aplicável | Prevenção: sem pull_request_target; actions por SHA + actions.lock; permissões mínimas; escrita só via PR do update-languages-card.yml. Detecção: zizmor (test.yml), Scorecard (scorecard.yml), lockfile.yml. Teste/evidência: job zizmor e verificação do lockfile em PR. |
| 20 | Conta bot/GitHub roubada | aplicável | Prevenção: escrita no repo só por PR revisável; CODEOWNERS define dono; token do workflow com contents/pull-requests write só no job update. Detecção: canário A49 plantado (seção Detecção) e demais controles internos fora da superfície pública. Teste/evidência: docs/INCIDENT-RESPONSE.md com rotação/revogação e tabletop registrado. |
| 21 | KEV sem patch | aplicável | Prevenção: atheris pinado com hash e auditado; actions atualizadas via Dependabot com cooldown de 7 dias. Detecção: pip-audit --strict em fuzz/requirements-fuzz.txt (test.yml), Dependabot pip+actions, KEV×inventário registrado acima. Teste/evidência: job pip-audit bloqueante (14/12/2026). |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo (docker/k8s) — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo (cloud/k8s) — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | Prevenção: mantenedor único declarado em CODEOWNERS; mudança sensível exige PR, não push direto do bot. Detecção: histórico Git completo e Scorecard. Teste/evidência: revisão do PR gerado pelo workflow do card antes do merge. |
| 28 | Físico: tela/dispositivo | aplicável | Prevenção: nenhum segredo local é necessário para rodar os scripts (token só no CI); tela exposta não revela credencial. Detecção: canário A49 plantado (seção Detecção) e demais controles internos fora da superfície pública. Teste/evidência: docs/INCIDENT-RESPONSE.md (revogar token e sessões). |
| 29 | Privacidade/LGPD/RIPD | N/A | superfície inexistente: só dados públicos do próprio perfil via API; sem coleta nem tratamento de dado pessoal de terceiros — nunca por improbabilidade |
| 30 | Webhook replay/pagamento | N/A | superfície inexistente neste repo (pagamento) — nunca por improbabilidade |
| 31 | Race/TOCTOU | aplicável | Prevenção: concurrency group update-languages-card com cancel-in-progress: false serializa as atualizações do card/README. Detecção: PR duplicada/conflitante aparece para revisão humana. Teste/evidência: declaração de concurrency em update-languages-card.yml conferida na auditoria 14/12/2026. |
| 32 | DNS takeover/email spoof | aplicável | Prevenção: sem domínio próprio nem e-mail do projeto — perfil e Pages no domínio do GitHub, sem DNS para sequestrar. Detecção: canário A49 plantado (seção Detecção) e demais controles internos fora da superfície pública. Teste/evidência: ausência de CNAME/domínio customizado no repo. |
| 33 | Localhost/dev server exposto | N/A | superfície inexistente neste repo (backend/desktop/web) — nunca por improbabilidade |
| 34 | Extensão editor/navegador maliciosa | aplicável | Prevenção: scripts rodam em CI limpo, não dependem de extensão de editor/navegador; pre-commit pinado. Detecção: CodeQL e zizmor sobre o que entra no repo. Teste/evidência: pre-commit.yml executando os hooks em PR. |
| 35 | Malware que chama LLM/agente atacante | aplicável | Prevenção: nenhum agente/LLM executa código deste repo; entrada da API é dado escapado, nunca instrução. Detecção: testes adversariais com payload em descrição de repo. Teste/evidência: tests/test_adversario.py. |
| 36 | Data poisoning/backdoor | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 38 | Backup/ransomware/restore | N/A | superfície inexistente neste repo (backend/dados) — nunca por improbabilidade |
| 39 | Log forjado/ausente | aplicável | Prevenção: cada workflow registra log no Actions (quem disparou, o que mudou via PR); scripts imprimem só resumo de linguagens, nunca o token. Detecção: log do Actions + histórico de PRs do card. Teste/evidência: runs do update-languages-card.yml e test.yml auditáveis; erro da API sai sem escrever arquivo. |
| 40 | Licença/acessibilidade/performance | aplicável | Prevenção: README em pt-BR com texto alternativo nas imagens do perfil; card SVG com título e percentuais em texto. Detecção: revisão de conteúdo do perfil. Teste/evidência: docs/MATRIZ-TESTES.md declara camada de acessibilidade/visual como N/A de UI interativa (sem app), com o card coberto por teste de geração. |
