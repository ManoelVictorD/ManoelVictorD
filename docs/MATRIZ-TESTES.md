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
| Carga | evidência | tests/test_camadas_esp14.py (24/12/2026): tabela com 5.000 projetos, teto de paginação dos geradores, montada dentro do orçamento de 2 s com contagem exata de linhas; medido localmente em 0,030 s |
| Estresse | evidência | tests/test_camadas_esp14.py (24/12/2026): 200 descrições hostis de 10 mil caracteres e nomes de 500 caracteres terminam dentro de 5 s, uma linha por projeto e sem coluna extra; card com bytes extremos segue XML válido limitado a 5 linhas |
| Soak | evidência | tests/test_camadas_esp14.py (24/12/2026): 300 rodadas alternadas dos dois geradores com saída determinística, mesmo resumo SHA-256, e crescimento de memória rastreada abaixo de 4 MiB após o aquecimento |
| Spike | evidência | tests/test_camadas_esp14.py (24/12/2026): rajada de 64 chamadas concorrentes aos geradores, resultado idêntico ao sequencial, sem erro nem mistura |
| Segurança SAST | evidência | CodeQL/Semgrep bloqueante no CI (A3/A19) |
| Segurança DAST | N/A | sem site publicado |
| Segurança IAST | N/A | sem runtime instrumentável em produção (sem servidor hospedado próprio) |
| SCA | evidência | SCA + Dependabot + SBOM no CI (A2/A25) |
| Secret scan | evidência | Gitleaks + TruffleHog bloqueantes (A1/A42/A51) |
| Fuzz | evidência | fuzz de parsers/entradas no CI (A46) |
| Pentest | evidência | tests/test_camadas_esp14.py (24/12/2026): bateria adversarial de SSRF com variantes de URL recusadas, links perigosos nunca clicáveis, injeção de Markdown e HTML neutralizada e SVG sem elemento script nem atributo de evento no XML parseado |
| Mutação | evidência | scripts/mutation_check.py — 7 mutantes nomeados mortos, job cobertura-mutacao no CI (16/12, ampliado em 23/12/2026 com os 2 mutantes da reconciliação A49 x superfície pública) |
| Property-based | evidência | testes com semente fixa em tests/test_elevacao.py (16/12) |
| Snapshot | N/A | saídas determinísticas cobertas por unidade/contrato |
| Compatibilidade | evidência | tests/test_camadas_esp14.py (24/12/2026): Python 3.12 declarado na manutenção igual ao 3.12.16 fixado em todos os workflows, geradores só com biblioteca padrão e sintaxe aceita pela gramática 3.12, SVG e tabela gerados parseáveis no formato renderizado pelo GitHub |
| Dispositivo | N/A | sem hardware nem interface touch |
| Responsivo | N/A | sem interface web |
| Offline/PWA | N/A | sem PWA nem site publicado |
| Migração/dados | evidência | tests/test_camadas_esp14.py (24/12/2026): seção em formato antigo migra para a tabela preservando byte a byte o texto fora dos marcadores, rodada repetida com os mesmos dados não muda um byte e os projetos curados permanecem |
| Backup/restore | N/A | sem dados persistentes do usuário (superfície inexistente; THREAT-MODEL já registrava N/A) |
| Caos/resiliência | evidência | tests/test_camadas_esp14.py (24/12/2026): falha de rede, tempo esgotado, erro da API e resposta malformada injetados preservam o README e o card anteriores sem escrita parcial; falha na segunda página da paginação aborta |
| Observabilidade | evidência | tests/test_camadas_esp14.py (24/12/2026): registro de sucesso nomeia a contagem gerada, registro de falha nomeia o erro e que nada foi alterado, com código de saída 1; todo job de workflow declara timeout e SLO, resposta a incidente e rollback estão documentados |
| Aceitação/UAT | evidência | critérios e demo no README; revisão do Manoel pós-publicação |
| Regressão | evidência | suíte completa a cada push/PR no CI |
| Smoke/sanidade | evidência | smoke de marcadores e ausência de bastidor na vitrine em tests/test_elevacao.py (16/12) |
| Exploratório | evidência | sessão exploratória da auditoria quíntupla 14/12/2026 (frentes 1–5, cético A54) |
| i18n | evidência | tests/test_camadas_esp14.py (24/12/2026): README e documentos em UTF-8 sem mojibake nem caractere de substituição, normalização NFC estável e acentos do português sobrevivem à geração da tabela e do card |
| Usabilidade | N/A | sem interface de usuário final |
| Conformidade LGPD | evidência | THREAT-MODEL + minimização (B7/catálogo linha 29) |
| Firmware/HIL | N/A | sem firmware/hardware |

Elevação 16/12/2026: Performance, Mutação, Property-based, Smoke e Acessibilidade (SVG) fechados com evidência automatizada; coverage threshold 80% (medido 86%) bloqueante no CI. Fechamento 24/12/2026 (ESP-14): Carga, Estresse, Soak, Spike, Pentest, Compatibilidade, Migração/dados, Caos/resiliência, Observabilidade e i18n fechados com os 19 testes executáveis de tests/test_camadas_esp14.py sobre a superfície real dos geradores em lote, sem servidor e sem interface própria. Nenhum GAP aberto nesta data.
