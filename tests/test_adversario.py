"""Teste adversário do perfil ManoelVictorD (A21, baseline v2.3).

O adversário aqui é a API do GitHub: os geradores do README
(top-languages.svg e a seção de portfólio) interpolam dados da API
(nome de linguagem, nome/descrição/link do repositório) em SVG e em
tabela Markdown. Um valor hostil não pode quebrar a estrutura nem
injetar marcação — o SVG tem que continuar XML válido e a tabela tem
que continuar com 2 colunas por linha.

Só stdlib (unittest) — o workflow test.yml roda sem dependências.
Uso: python3 -m unittest discover -s tests -v
"""

import math
import os
import sys
import unittest
import xml.etree.ElementTree as ET

import importlib.util

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")


def _carregar(nome_arquivo, nome_modulo):
    caminho = os.path.join(SCRIPTS, nome_arquivo)
    spec = importlib.util.spec_from_file_location(nome_modulo, caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


# Os scripts têm hífen no nome (generate-languages-card.py) e não
# podem ser importados com `import` — carrega pelo caminho do arquivo.
card = _carregar("generate-languages-card.py", "generate_languages_card")
portfolio = _carregar("generate-portfolio-section.py", "generate_portfolio_section")


class TestCardDeLinguagens(unittest.TestCase):
    def test_nome_hostil_e_escapado_e_o_svg_continua_valido(self):
        hostis = [
            "<script>alert(1)</script>",
            "C++ & C#",
            'Linguagem "com aspas"',
            "A<B>C",
            "Ling\nQuebra",
        ]
        top = [(nome, 100) for nome in hostis]
        svg = card.gerar_svg(top, len(hostis) * 100)
        # XML válido: parseia sem erro e o texto volta literal.
        raiz = ET.fromstring(svg)
        textos = [el.text for el in raiz.iter("{http://www.w3.org/2000/svg}text")]
        for nome in hostis:
            self.assertIn(nome, textos, f"linguagem hostil sumiu do SVG: {nome!r}")
        self.assertNotIn("<script>", svg)
        self.assertIn("&lt;script&gt;", svg)
        self.assertIn("C++ &amp; C#", svg)

    def test_linguagem_normal_nao_muda(self):
        svg = card.gerar_svg([("Python", 700), ("JavaScript", 300)], 1000)
        raiz = ET.fromstring(svg)
        textos = [el.text for el in raiz.iter("{http://www.w3.org/2000/svg}text")]
        self.assertIn("Python", textos)
        self.assertIn("JavaScript", textos)
        self.assertIn("70.0%", svg)
        self.assertIn("30.0%", svg)

    def test_caractere_e_comercial_sozinho(self):
        svg = card.gerar_svg([("A&B", 100)], 100)
        ET.fromstring(svg)  # não pode levantar
        self.assertIn("A&amp;B", svg)


class TestSecaoDePortfolio(unittest.TestCase):
    def test_descricao_hostil_nao_quebra_a_tabela(self):
        linhas_hostis = [
            ("Repo A", "https://github.com/ManoelVictorD/a",
             "Descrição com | pipe e quebra\nde linha e [clique aqui](http://evil)"),
            ("Repo | B", "https://github.com/ManoelVictorD/b",
             "Outra | descrição\r\ncom CRLF e ![imagem](http://evil/x.png)"),
            ("Repo C", "https://github.com/ManoelVictorD/c",
             "<script>alert(1)</script>"),
        ]
        secao = portfolio.montar_tabela(linhas_hostis)
        linhas = secao.split("\n")
        # Marcadores + cabeçalho (2) + 1 linha por projeto + END.
        self.assertEqual(len(linhas), 2 + 1 + len(linhas_hostis) + 1)
        for linha in linhas[3:-1]:
            # Exatamente 2 colunas: 3 pipes não-escapados.
            pipes = [i for i, c in enumerate(linha) if c == "|" and (i == 0 or linha[i - 1] != "\\")]
            self.assertEqual(len(pipes), 3, f"linha com colunas a mais/menos: {linha!r}")
        # Os pipes hostis foram escapados (só as 2 primeiras linhas tinham |).
        self.assertIn("\\|", linhas[3])
        self.assertIn("\\|", linhas[4])
        # Nenhum link/imagem injetado sobrevive na forma crua: toda
        # ocorrência de "[...](...)" está precedida pela barra de escape.
        self.assertIn("\\[clique aqui](http://evil)", secao)
        self.assertEqual(
            secao.count("[clique aqui](http://evil)"),
            secao.count("\\[clique aqui](http://evil)"),
        )
        self.assertEqual(
            secao.count("[imagem](http://evil/x.png)"),
            secao.count("\\[imagem](http://evil/x.png)"),
        )
        # HTML da descrição sai escapado como texto, nunca marcação crua.
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", secao)
        self.assertNotIn("<script>alert(1)</script>", secao)

    def test_link_hostil_cai_no_fallback_do_perfil(self):
        hostis = [
            "javascript:alert(1)",
            "https://evil.com/phishing",
            "https://github.com/ManoelVictorD/a) extra",
            "https://github.com/ManoelVictorD/a com espaço",
            "",
            None,
        ]
        for link in hostis:
            self.assertEqual(
                portfolio._link_seguro(link),
                "https://github.com/ManoelVictorD",
                f"link hostil não caiu no fallback: {link!r}",
            )
        self.assertEqual(
            portfolio._link_seguro("https://github.com/ManoelVictorD/site-lafaiat"),
            "https://github.com/ManoelVictorD/site-lafaiat",
        )

    def test_curados_e_fallbacks_nao_mudam(self):
        secao = portfolio.montar_tabela(portfolio.CURATED)
        self.assertIn("Pulse360 Strategic Intelligence", secao)
        self.assertIn("https://hotm.art/S5UQdwQR", secao)
        self.assertIn("https://www.linkedin.com/in/manoelvictorduarte/", secao)

    def test_celula_vazia_e_none(self):
        self.assertEqual(portfolio._celula_segura(""), "")
        self.assertEqual(portfolio._celula_segura(None), "")
        self.assertEqual(portfolio._celula_segura("a|b\nc"), "a\\|b c")


class TestPrettify(unittest.TestCase):
    def test_nome_hostil_no_prettify(self):
        # prettify só capitaliza palavras; o sanitize acontece na tabela.
        self.assertEqual(portfolio.prettify("meu-bot-de-trading"), "Meu Bot De Trading")
        self.assertEqual(portfolio.prettify("a|b"), "A|b")



class TestRegressaoAuditoria1212(unittest.TestCase):
    """Frente 3 grupo C: vetores que quebravam na auditoria de 12/12."""

    def test_svg_total_e_bytes_nao_finitos(self):
        for total in (math.inf, math.nan, 0, -1):
            with self.assertRaises(ValueError):
                card.gerar_svg([("Python", 10)], total)
        # nbytes fora da faixa é travado: largura 0..300, pct 0..100.
        svg = card.gerar_svg([("Python", -500), ("Go", 10**9), ("Rust", math.nan)], 100)
        raiz = ET.fromstring(svg)
        textos = [el.text for el in raiz.iter("{http://www.w3.org/2000/svg}text")]
        self.assertIn("0.0%", textos)
        self.assertIn("100.0%", textos)
        self.assertNotIn("-500.0%", textos)

    def test_svg_controle_e_nome_longo(self):
        svg = card.gerar_svg([("Py\x00thon\x1b[31m", 50), ("X" * 500, 50)], 100)
        ET.fromstring(svg)  # XML válido: sem NUL/ESC
        self.assertNotIn("\x00", svg)
        self.assertNotIn("\x1b", svg)
        self.assertLess(len(svg), 2000)

    def test_celula_marcador_end_e_html(self):
        celula = portfolio._celula_segura("x <!-- PORTFOLIO:END --> y")
        self.assertNotIn("<!-- PORTFOLIO:END -->", celula)
        self.assertNotIn("<img", portfolio._celula_segura("<img src=x onerror=alert(1)>"))
        # Segunda rodada não apaga o que vem depois da seção.
        secao = portfolio.montar_tabela(
            [("n", "https://github.com/a/b", "x <!-- PORTFOLIO:END --> resto")]
        )
        readme = "ANTES\n" + secao + "\nDEPOIS IMPORTANTE\n"
        _before, rest = readme.split(portfolio.START, 1)
        _meio, after = rest.split(portfolio.END, 1)
        self.assertIn("DEPOIS IMPORTANTE", after)

    def test_link_pipe_barra_e_controle(self):
        for link in (
            "https://github.com/a|b",
            "https://github.com/a\\b",
            "https://github.com/a\x01b",
        ):
            self.assertEqual(
                portfolio._link_seguro(link), "https://github.com/ManoelVictorD"
            )

    def test_montar_tabela_valida_o_proprio_link(self):
        secao = portfolio.montar_tabela([("n", "javascript:alert(1)", "d")])
        self.assertNotIn("javascript:", secao)
        secao = portfolio.montar_tabela(
            [("n", "https://user@evil.example/x", "d")]
        )
        self.assertNotIn("evil.example", secao)

    def test_prettify_none(self):
        self.assertEqual(portfolio.prettify(None), "")

    def test_api_get_recusa_host_fora_da_api(self):
        with self.assertRaises(ValueError):
            card.api_get("https://evil.example/repos", "token-fake")


class TestAuditoria1412BlocoA(unittest.TestCase):
    """Regressões 14/12/2026: paginação do card e redirect sem token."""

    def test_card_pagina_alem_de_100_repos(self):
        chamadas = []

        def buscar(url, token):
            chamadas.append(url)
            if url.endswith("page=1"):
                return [{"name": f"r{i}"} for i in range(100)]
            return [{"name": "r100"}, {"name": "r101"}]

        repos = card.fetch_repos("token-fake", buscar=buscar)
        self.assertEqual(len(repos), 102)
        self.assertEqual(len(chamadas), 2)
        self.assertIn("page=2", chamadas[1])

    def test_card_resposta_nao_lista_aborta(self):
        with self.assertRaises(SystemExit):
            card.fetch_repos("token-fake", buscar=lambda url, token: {"erro": 1})

    def test_redirect_para_outro_host_remove_authorization(self):
        import urllib.request

        for modulo in (card, portfolio):
            handler = modulo._RedirectSemVazarToken()
            req = urllib.request.Request("https://api.github.com/users/x/repos")
            req.add_header("Authorization", "Bearer token-fake")
            novo = handler.redirect_request(
                req, None, 302, "Found", {}, "https://evil.example/rouba"
            )
            self.assertNotIn(
                "authorization", {k.lower() for k in novo.headers}, modulo.__name__
            )
            # Mesmo host https: o header permanece (fluxo normal da API).
            req2 = urllib.request.Request("https://api.github.com/users/x/repos")
            req2.add_header("Authorization", "Bearer token-fake")
            novo2 = handler.redirect_request(
                req2, None, 302, "Found", {}, "https://api.github.com/repos/1"
            )
            self.assertIn(
                "authorization", {k.lower() for k in novo2.headers}, modulo.__name__
            )
            # Downgrade https->http no mesmo host também remove.
            req3 = urllib.request.Request("https://api.github.com/users/x/repos")
            req3.add_header("Authorization", "Bearer token-fake")
            novo3 = handler.redirect_request(
                req3, None, 302, "Found", {}, "http://api.github.com/repos/1"
            )
            self.assertNotIn(
                "authorization", {k.lower() for k in novo3.headers}, modulo.__name__
            )


if __name__ == "__main__":
    unittest.main()
