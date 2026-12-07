# Teste adversário — ManoelVictorD (perfil)

Data: 2026-12-07 · Baseline v2.3 (A21) · Executor: teste automatizado
`tests/test_adversario.py` (8 testes, só stdlib `unittest`) — roda no
CI no workflow `test.yml` e localmente com
`python3 -m unittest discover -s tests -v`.

O adversário aqui é a **API do GitHub**: os dois scripts do perfil
interpolam dados da API (nome de linguagem, nome/descrição/link do
repositório) em SVG e em tabela Markdown do README. Um valor hostil
não pode quebrar a estrutura nem injetar marcação — o SVG tem que
continuar XML válido e a tabela tem que continuar com 2 colunas por
linha.

## Vetores executados (todos passam)

| # | Vetor | Resultado |
|---|---|---|
| 1 | Nome de linguagem com `<script>`, `&`, aspas, `<`/`>`, quebra de linha no SVG | **ACHADO REAL — corrigido.** Antes: o nome era interpolado cru no `<text>` — um `<` quebrava o XML do card. Depois: `xml.sax.saxutils.escape()` antes de interpolar; o SVG parseia como XML válido e o texto volta literal. |
| 2 | Linguagem normal (`Python`, `JavaScript`) | Seguro: o SVG continua igual (70.0%/30.0% no teste) — o escape não altera o caso normal. |
| 3 | Descrição com `\|`, quebra de linha, CRLF e link `[clique aqui](http://evil)` na tabela | **ACHADO REAL — corrigido.** Antes: `\|` criava coluna extra, a quebra criava linha extra e o `[texto](url)` injetava um link clicável na descrição. Depois: `_celula_segura()` (`\|` → `\|`, quebras → espaço, `[` → `\[`); a tabela mantém 2 colunas por linha e nenhuma ocorrência de `[...](...)` sobrevive sem o escape. |
| 4 | Imagem injetada na descrição (`![imagem](http://evil/x.png)`) | **ACHADO REAL — corrigido.** Mesmo vetor do nº 3: o `[` escapado mata a sintaxe de imagem também. |
| 5 | Link hostil (`javascript:`, `https://evil.com`, com `)` ou espaço, vazio, `None`) | **ACHADO REAL — corrigido.** Antes: o `html_url` ia cru para `[nome](link)`. Depois: `_link_seguro()` na fronteira (só `https://github.com/`, o resto cai no fallback do perfil). |
| 6 | Links curados (LinkedIn, Hotmart) | Seguro: continuam intactos — são constantes do arquivo e não passam pelo validador de links da API. |
| 7 | Célula vazia / `None` | Seguro: vira string vazia, sem exceção. |
| 8 | `prettify` com nome hostil (`a\|b`) | Seguro: o `prettify` só capitaliza; a sanitização acontece na tabela (`_celula_segura`). |

## Correções aplicadas (2026-12-07)

- `scripts/generate-languages-card.py`: `escape_xml(lang)` no SVG
  + extração de `gerar_svg(top, total)` (testável sem chamar a API).
- `scripts/generate-portfolio-section.py`: `_celula_segura()`,
  `_link_seguro()` (aplicado aos links da API no `main`) +
  extração de `montar_tabela(rows)`.

## Como rodar

```bash
python3 -m unittest discover -s tests -v   # 8 testes
```

## Limitações (o que NÃO foi testado)

- A API real do GitHub nunca foi chamada: os valores hostis são
  passados direto às funções (`gerar_svg`, `montar_tabela`). O
  `fetch_repos`/`api_get` (rede + paginação) não é exercitado.
- Os nomes de linguagem reais vêm do Linguist (conjunto fechado):
  o teste usa nomes fictícios hostis justamente para provar que o
  código não confia nisso.
