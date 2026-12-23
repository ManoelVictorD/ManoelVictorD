# Matriz de camadas de testes — ManoelVictorD (baseline A65, regra 36)

Auditoria quíntupla 14/12/2026. Todas as camadas da matriz canônica
(`matriz-camadas-testes.md`) consideradas: evidência automatizada, ou N/A
justificado por superfície inexistente (nunca por improbabilidade), ou GAP
nomeado com dono e prazo. Camada com GAP não é conformidade declarada.

| Camada | Estado | Evidência / motivo do N/A / GAP |
|---|---|---|
| Unidade | evidência | suíte em tests/test_adversario.py (+0 arquivos) rodando no CI |
| Componente | evidência | testes de componente/módulo na suíte do CI |
| Integração | evidência | testes de integração/fluxo na suíte do CI |
| Contrato/API | evidência | schema/validação de entrada testados na suíte |
| Sistema | evidência | fluxo completo exercitado pela suíte |
| E2E/UI | N/A | sem interface web |
| Acessibilidade | evidência | SVG com role=img/title/desc + teste (16/12); sem UI interativa |
| Visual/regressão | N/A | sem interface web |
| Performance | evidência | orçamento em tests/test_elevacao.py (geradores, 16/12) |
| Carga | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Estresse | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Soak | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Spike | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Segurança SAST | evidência | CodeQL/Semgrep bloqueante no CI (A3/A19) |
| Segurança DAST | N/A | sem site publicado |
| Segurança IAST | N/A | sem runtime instrumentável em produção (sem servidor hospedado próprio) |
| SCA | evidência | SCA + Dependabot + SBOM no CI (A2/A25) |
| Secret scan | evidência | Gitleaks + TruffleHog bloqueantes (A1/A42/A51) |
| Fuzz | evidência | fuzz de parsers/entradas no CI (A46) |
| Pentest | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Mutação | evidência | scripts/mutation_check.py — 7 mutantes nomeados mortos, job cobertura-mutacao no CI (16/12, ampliado em 23/12/2026 com os 2 mutantes da reconciliação A49 x superfície pública) |
| Property-based | evidência | testes com semente fixa em tests/test_elevacao.py (16/12) |
| Snapshot | N/A | saídas determinísticas cobertas por unidade/contrato |
| Compatibilidade | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23); evidência genérica removida na auditoria quíntupla 15/12/2026 (A65) |
| Dispositivo | N/A | sem hardware nem interface touch |
| Responsivo | N/A | sem interface web |
| Offline/PWA | N/A | sem PWA nem site publicado |
| Migração/dados | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Backup/restore | N/A | sem dados persistentes do usuário (superfície inexistente; THREAT-MODEL já registrava N/A) |
| Caos/resiliência | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23); evidência genérica removida na auditoria quíntupla 15/12/2026 (A65) |
| Observabilidade | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Aceitação/UAT | evidência | critérios e demo no README; revisão do Manoel pós-publicação |
| Regressão | evidência | suíte completa a cada push/PR no CI |
| Smoke/sanidade | evidência | smoke de marcadores e ausência de bastidor na vitrine em tests/test_elevacao.py (16/12) |
| Exploratório | evidência | sessão exploratória da auditoria quíntupla 14/12/2026 (frentes 1–5, cético A54) |
| i18n | GAP | aplicável sem evidência automatizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Usabilidade | N/A | sem interface de usuário final |
| Conformidade LGPD | evidência | THREAT-MODEL + minimização (B7/catálogo linha 29) |
| Firmware/HIL | N/A | sem firmware/hardware |

Elevação 16/12/2026: Performance, Mutação, Property-based, Smoke e Acessibilidade (SVG) fechados com evidência automatizada; coverage threshold 80% (medido 86%) bloqueante no CI. GAPs restantes (dono Pôti, prazo 2026-12-21): Carga, Estresse, Soak, Spike, Pentest, Compatibilidade, Migração/dados, Caos/resiliência, Observabilidade, i18n — vários são de superfície de servidor/carga inexistente neste repo de perfil e serão reclassificados N/A justificado ou evidência na re-verificação, nunca por improbabilidade.
