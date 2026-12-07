# Resposta a incidentes — ManoelVictorD (perfil)

Data: 2026-12-07 · Baseline v2.3 (A26)

## Quem age

O repositório é o perfil de Manoel Victor Duarte, mantido só por
ele. Quem detecta, contém e registra é o mantenedor. O repositório
não tem site nem backend — os incidentes aqui são de conteúdo
(README/card errado) ou de credencial (token).

## Como detectar

- O próprio mantenedor vendo o card ou a tabela errados no perfil.
- CI vermelho, Dependabot, secret scanning ou CodeQL com alerta
  novo (os workflows rodam diariamente).
- Alerta do GitHub sobre token vazado ou uso anormal.

## Contenção (nesta ordem)

1. **Reverta o commit suspeito** (revert no `main` + push) — o
   card e o README voltam ao estado anterior; o workflow diário
   regenera o conteúdo correto na próxima execução.
2. **Se o conteúdo ruim vier da API** (repo com descrição hostil):
   corrija o repo de origem — o card/tabela refletem a API na
   próxima execução diária.
3. **Se o `GITHUB_TOKEN` vazar ou for mal usado**: o token de
   workflow é efêmero (morre com a execução) — não há o que
   revogar. Se um token pessoal (PAT) vazar, revogue-o em
   Settings → Developer settings → Personal access tokens.
4. **Se um segredo vazar num commit**: revogue-o na origem
   imediatamente (não basta apagar do repo — o histórico guarda).

## Classificação e prazo

| Severidade | Exemplo | Prazo para conter |
|---|---|---|
| Crítica | README/card com phishing (link trocado para site malicioso); token pessoal vazado | Imediato (minutos) |
| Alta | Card corrompido (SVG inválido); tabela quebrada | Até 4 h |
| Média | CI vermelho, alerta Dependabot | Até 24 h |
| Baixa | Documentação desatualizada, aviso de depreciação | Próxima janela de manutenção |

## Comunicação

- Não há usuários finais nem dados pessoais: a comunicação é o
  registro (abaixo). Se o perfil exibir phishing, avise os
  contatos que possam ter clicado.

## Registro (obrigatório — nenhum incidente some sem registro)

Abra uma issue no repositório com:

- data/hora (America/Sao_Paulo), como foi detectado;
- o que aconteceu (commits, prints — sem colar segredos);
- contenção aplicada e horário de cada passo;
- causa raiz (quando conhecida) e correção aplicada (commit);
- o que muda para não repetir (teste, alerta, controle novo).

## Pós-incidente

- Rode o teste adversário
  (`python3 -m unittest discover -s tests -v`) e force a
  regeneração do card e da seção antes de considerar resolvido.
- Reavalie o `THREAT-MODEL.md` se o incidente revelar um vetor
  novo — o modelo de ameaça é atualizado, não arquivado.
