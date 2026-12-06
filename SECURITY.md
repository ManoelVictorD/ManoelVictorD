# Security Policy — Perfil GitHub (ManoelVictorD)

## Supported Versions

| Version | Supported |
| ------- | --------- |
| `main` (perfil atual) | ✅ |
| Commits anteriores | ❌ |

Este repositório é o **README do perfil GitHub** de Manoel Victor Duarte
(m@noelvictor): conteúdo em Markdown, um SVG gerado diariamente
(`top-languages.svg`) e dois scripts Python (só stdlib) que rodam no
GitHub Actions para regenerar o card de linguagens e a seção de portfólio
do README. Não há site, backend, banco de dados, autenticação nem coleta
de dados de visitantes.

## Reporting a Vulnerability

**Não abra uma issue pública para reportar uma vulnerabilidade.**

Reporte de forma privada, por um destes canais:

1. **GitHub Security Advisories** (preferido): na página do repositório,
   **Security → Report a vulnerability**.
2. **E-mail:** victorduarterabelo@live.com, com o assunto
   `[SECURITY] perfil GitHub — <resumo curto>`.

O que incluir no reporte: o que você encontrou, onde (arquivo/linha),
como reproduzir, e o impacto que você avalia.

**Prazos:** confirmação de recebimento em até **72 horas**; avaliação e
plano de correção informados na sequência.

## Scope

O que este repositório **é**:

- Um README de perfil (Markdown + badges) e um SVG gerado por script.
- Dois scripts Python (`scripts/`) que consultam a **API pública do
  GitHub** (repositórios públicos, sem token próprio — usam o
  `GITHUB_TOKEN` do workflow, com permissão mínima `contents: write`
  só para commitar o SVG e o README de volta) e escrevem arquivos locais.
  Os scripts não executam entrada externa, não usam `eval`/`exec` e não
  fazem upload de nada para fora do repositório.
- Um workflow de animação da grade de contribuições (`snake.yml`) que
  publica um SVG no branch `output`.

O que este repositório **não é** (fora de escopo para reportes aqui):

- A conta pessoal do GitHub, o LinkedIn, o Instagram, o WhatsApp e o
  site `armadaine.online` — serviços de terceiros, com seus próprios
  canais de reporte.

## Boas práticas já aplicadas

- **Nenhum segredo no repositório.** Não há `.env`, token, chave de API
  ou credencial — e nunca deve haver. Secret scanning + push protection
  estão habilitados; Dependabot alerts + security updates habilitados.
- Todos os links externos do README com `target="_blank"` têm
  `rel="noopener noreferrer"`.
- Todas as Actions dos workflows estão pinadas por hash de commit (com a
  tag em comentário) e os jobs rodam com permissão mínima
  (`contents: write` só nos jobs que precisam commitar).
- Os scripts Python usam só a stdlib, validam a origem dos dados
  (API pública do GitHub via HTTPS) e falham sem escrever arquivo
  parcial se a API falhar.
- CodeQL com queries `security-extended` roda sobre os scripts Python
  (workflow `codeql.yml`, 2026-12-06).
- Branch `main` protegida (2026-12-06): force-push e deleção bloqueados.
  Não há exigência de PR nem de status checks: o workflow diário de
  atualização do card usa `GITHUB_TOKEN` (não-admin) e precisa continuar
  podendo pushar direto no `main` — uma exigência de PR quebraria essa
  automação. O fluxo de push via API segue funcionando — verificado por
  push após a ativação.

## Resposta a incidente

Se uma vulnerabilidade ou incidente for encontrado neste repositório:

1. **Quem age:** Manoel Victor Duarte (mantenedor) — ou quem ele designar.
2. **Conter:** revogar o segredo/credencial afetado imediatamente (se houver);
   reverter o commit problemático; se o README ou o SVG gerado estiver
   afetado, corrigir na `main` (o perfil atualiza no push).
3. **Prazo:** vulnerabilidade confirmada de severidade alta/crítica — correção
   em até **24h**; confirmação de recebimento do reporte em até **72h**
   (ver "Reporting a Vulnerability" acima).
4. **Comunicar:** avisar quem reportou pelo canal do reporte.
5. **Registrar:** post-mortem curto no CHANGELOG.md do repositório (o que
   aconteceu, causa, correção, como evitar de novo). O perfil não tem
   CHANGELOG próprio — o registro fica no commit de correção e, quando
   houver, no CHANGELOG do repositório afetado.
