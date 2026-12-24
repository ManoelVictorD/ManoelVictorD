"""Camadas ESP-14 fechadas em 24/12/2026 (matriz de testes).

Superfície real deste repositório: dois geradores Python de biblioteca
padrão executados em lote pelo GitHub Actions, sem servidor, sem
interface própria e sem dado persistente de usuário. Cada camada é
provada sobre essa superfície, de forma proporcional e medida:
carga, estresse, soak e spike sobre os geradores com tetos medidos;
pentest como bateria adversarial de entradas e de URLs; compatibilidade
das versões declaradas; migração e idempotência dos dados gerados;
caos com falha injetada e degradação sem escrita parcial;
observabilidade pelos registros e códigos de saída; i18n pela
integridade do texto em português. Só biblioteca padrão.
"""
import ast
import contextlib
import hashlib
import importlib.util
import io
import os
import re
import sys
import tempfile
import time
import tracemalloc
import unicodedata
import unittest
import urllib.error
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def _carregar(nome_arquivo, nome_modulo):
    spec = importlib.util.spec_from_file_location(
        nome_modulo, os.path.join(SCRIPTS, nome_arquivo)
    )
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


card = _carregar("generate-languages-card.py", "generate_languages_card_esp14")
portfolio = _carregar("generate-portfolio-section.py", "generate_portfolio_esp14")


def _linhas(n, descricao="Descrição do projeto"):
    return [
        (f"projeto-{i}", f"https://github.com/ManoelVictorD/projeto-{i}", descricao)
        for i in range(n)
    ]


class TestCargaEstresseSpikeSoak(unittest.TestCase):
    """Carga, estresse, spike e soak sobre os geradores em lote."""

    def test_carga_teto_de_paginacao_com_orcamento_medido(self):
        # Carga: 5.000 projetos é o teto de paginação dos geradores
        # (50 páginas de 100). A tabela inteira monta dentro do
        # orçamento e com o número exato de linhas.
        inicio = time.perf_counter()
        tabela = portfolio.montar_tabela(_linhas(5000))
        duracao = time.perf_counter() - inicio
        self.assertEqual(tabela.count("\n| ["), 5000)
        self.assertLess(duracao, 2.0)

    def test_estresse_entradas_extremas_terminam_limitadas(self):
        # Estresse: descrições de 10 mil caracteres com caracteres
        # hostis e nomes longos não travam nem estouram a estrutura:
        # uma linha por projeto e nenhuma coluna extra.
        descricao = ("texto | [link](https://exemplo.invalid) <b>çãé</b> " * 200)[:10000]
        linhas = [(f"nome-{'x' * 500}-{i}", "https://github.com/ManoelVictorD/x", descricao)
                  for i in range(200)]
        inicio = time.perf_counter()
        tabela = portfolio.montar_tabela(linhas)
        self.assertLess(time.perf_counter() - inicio, 5.0)
        corpo = [ln for ln in tabela.splitlines() if ln.startswith("| [")]
        self.assertEqual(len(corpo), 200)
        for ln in corpo:
            # Só os dois separadores estruturais sem escape.
            self.assertEqual(len(re.findall(r"(?<!\\)\|", ln)), 3)
        # Card com bytes extremos continua XML válido e limitado a 5 linhas.
        svg = card.gerar_svg([(f"Lang{i}", 10**18) for i in range(50)], 10**18)
        ET.fromstring(svg)
        self.assertEqual(svg.count("<circle"), 5)

    def test_spike_rajada_concorrente_resultado_identico(self):
        # Spike: rajada de 64 chamadas simultâneas aos geradores, como
        # execuções sobrepostas do workflow. Funções puras: todo
        # resultado é idêntico ao sequencial, sem erro nem mistura.
        esperado_tabela = portfolio.montar_tabela(_linhas(300))
        esperado_svg = card.gerar_svg([("Python", 70), ("Go", 30)], 100)

        def tarefa(_):
            return (
                portfolio.montar_tabela(_linhas(300)),
                card.gerar_svg([("Python", 70), ("Go", 30)], 100),
            )

        with ThreadPoolExecutor(max_workers=16) as pool:
            resultados = list(pool.map(tarefa, range(64)))
        for tabela, svg in resultados:
            self.assertEqual(tabela, esperado_tabela)
            self.assertEqual(svg, esperado_svg)

    def test_soak_repeticao_sem_crescimento_nem_deriva(self):
        # Soak proporcional ao lote diário: 300 rodadas alternadas dos
        # dois geradores. A saída é determinística (mesmo resumo) e a
        # memória rastreada não cresce de forma relevante entre o
        # aquecimento e o fim.
        def rodada():
            tabela = portfolio.montar_tabela(_linhas(200))
            svg = card.gerar_svg([("Python", 60), ("TypeScript", 40)], 100)
            return hashlib.sha256((tabela + svg).encode("utf-8")).hexdigest()

        tracemalloc.start()
        try:
            for _ in range(30):
                rodada()
            _, pico_aquecimento = tracemalloc.get_traced_memory()
            resumos = {rodada() for _ in range(270)}
            _, pico_final = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        self.assertEqual(len(resumos), 1)
        self.assertLess(pico_final - pico_aquecimento, 4 * 1024 * 1024)


class TestPentestEntradasEUrls(unittest.TestCase):
    """Pentest: bateria adversarial contra as fronteiras de entrada."""

    def test_ssrf_variantes_de_url_recusadas(self):
        # O token só pode sair para https://api.github.com/: esquema
        # rebaixado, subdomínio falso, userinfo e host parecido caem.
        for url in (
            "http://api.github.com/repos",
            "https://api.github.com.exemplo.invalid/repos",
            "https://api.github.com@exemplo.invalid/repos",
            "https://api-github.com/repos",
            "https://exemplo.invalid/api.github.com/repos",
            "//api.github.com/repos",
            "file:///etc/passwd",
            "",
            None,
        ):
            with self.assertRaises(ValueError, msg=repr(url)):
                card.api_get(url, "token-de-teste")

    def test_links_perigosos_nunca_clicaveis(self):
        for link in (
            "javascript:alert(1)",
            "data:text/html,<script>alert(1)</script>",
            "https://exemplo.invalid@evil.invalid/x",
            "https://github.com/ManoelVictorD/x)|[clique](https://evil.invalid",
            "https://github.com/ManoelVictorD/x`codigo`",
            "https://github.com/ManoelVictorD/x\n| linha nova",
        ):
            tabela = portfolio.montar_tabela([("Projeto", link, "desc")])
            self.assertNotIn("javascript:", tabela)
            self.assertNotIn("data:text", tabela)
            self.assertNotIn("evil.invalid", tabela)
            self.assertEqual(len([ln for ln in tabela.splitlines()
                                  if ln.startswith("| [")]), 1)

    def test_injecao_markdown_e_html_na_descricao(self):
        descricao = (
            "![img](https://evil.invalid/x.png) [clique](https://evil.invalid) "
            "<script>alert(1)</script> <img src=x onerror=alert(1)> "
            "<!-- PORTFOLIO:END --> fim"
        )
        tabela = portfolio.montar_tabela(
            [("Projeto", "https://github.com/ManoelVictorD/x", descricao)]
        )
        self.assertNotIn("<script>", tabela)
        self.assertNotIn("<img", tabela)
        self.assertNotIn("<!--", tabela.replace(portfolio.START, "").replace(portfolio.END, ""))
        # Os colchetes escapados impedem link e imagem clicáveis.
        self.assertIn("\\[clique]", tabela)
        self.assertIn("!\\[img]", tabela)

    def test_svg_sem_script_nem_evento(self):
        svg = card.gerar_svg(
            [('<script>alert(1)</script>', 50),
             ('" onload="alert(1)', 30),
             ("&xxe;<!ENTITY x 'y'>", 20)],
            100,
        )
        raiz = ET.fromstring(svg)
        self.assertNotIn("<script>", svg)
        self.assertNotIn("<!ENTITY", svg)
        # O texto hostil fica em nó de texto: nenhum elemento ganha
        # atributo de evento e nenhum elemento script nasce.
        for elemento in raiz.iter():
            self.assertFalse(elemento.tag.endswith("script"))
            for atributo in elemento.attrib:
                self.assertFalse(atributo.lower().startswith("on"), atributo)


class TestCompatibilidadeDeclarada(unittest.TestCase):
    """Compatibilidade: versões e formatos declarados conferem."""

    def test_python_declarado_igual_em_todos_os_workflows(self):
        # A versão declarada na manutenção é a mesma fixada em todos os
        # workflows que executam Python, e o interpretador da suíte a
        # atende na série 3.12.
        with open(os.path.join(RAIZ, "docs", "MANUTENCAO.md"), encoding="utf-8") as fh:
            self.assertIn("Python 3.12", fh.read())
        versoes = set()
        pasta = os.path.join(RAIZ, ".github", "workflows")
        for nome in sorted(os.listdir(pasta)):
            if nome.endswith(".yml"):
                with open(os.path.join(pasta, nome), encoding="utf-8") as fh:
                    versoes.update(re.findall(r"python-version:\s*['\"]?([\d.]+)", fh.read()))
        self.assertEqual(versoes, {"3.12.16"})
        self.assertEqual(sys.version_info[:2], (3, 12))

    def test_scripts_so_biblioteca_padrao_e_sintaxe_312(self):
        # Sem dependência externa: todo import dos geradores pertence
        # à biblioteca padrão, e a sintaxe é aceita pela gramática 3.12.
        for nome in ("generate-languages-card.py", "generate-portfolio-section.py",
                     "verificar_superficie_publica.py"):
            with open(os.path.join(SCRIPTS, nome), encoding="utf-8") as fh:
                fonte = fh.read()
            arvore = ast.parse(fonte, filename=nome, feature_version=(3, 12))
            for no in ast.walk(arvore):
                if isinstance(no, ast.Import):
                    modulos = [alias.name.split(".")[0] for alias in no.names]
                elif isinstance(no, ast.ImportFrom) and no.module:
                    modulos = [no.module.split(".")[0]]
                else:
                    continue
                for modulo in modulos:
                    self.assertIn(modulo, sys.stdlib_module_names, f"{nome}: {modulo}")

    def test_formatos_gerados_parseaveis(self):
        # SVG gerado é XML válido e a tabela gerada tem cabeçalho e
        # separador no formato que o GitHub renderiza.
        ET.fromstring(card.gerar_svg([("Python", 1)], 1))
        with open(os.path.join(RAIZ, "top-languages.svg"), encoding="utf-8") as fh:
            ET.fromstring(fh.read())
        tabela = portfolio.montar_tabela(_linhas(2))
        linhas = tabela.splitlines()
        self.assertEqual(linhas[1], "| Projeto | Descrição |")
        self.assertEqual(linhas[2], "|---|---|")


class TestMigracaoEIdempotencia(unittest.TestCase):
    """Migração e dados: formato antigo migra e a rodada repete igual."""

    def _rodar_portfolio(self, readme, repos):
        orig_fetch, orig_argv = portfolio.fetch_repos, sys.argv
        try:
            portfolio.fetch_repos = lambda: repos
            sys.argv = ["prog", readme]
            with contextlib.redirect_stdout(io.StringIO()):
                return portfolio.main()
        finally:
            portfolio.fetch_repos, sys.argv = orig_fetch, orig_argv

    def test_migracao_formato_antigo_preserva_fora_dos_marcadores(self):
        repos = [{"name": "projeto-novo",
                  "html_url": "https://github.com/ManoelVictorD/projeto-novo",
                  "description": "Descrição nova", "created_at": "2026-12-24",
                  "fork": False}]
        with tempfile.TemporaryDirectory() as tmp:
            readme = os.path.join(tmp, "README.md")
            antes = "# Perfil\n\nTexto antes, com acentuação.\n\n"
            depois = "\n\nTexto depois, intacto.\n"
            with open(readme, "w", encoding="utf-8") as fh:
                fh.write(antes + portfolio.START
                         + "\n- lista antiga sem tabela\n- outro item\n"
                         + portfolio.END + depois)
            self.assertEqual(self._rodar_portfolio(readme, repos), 0)
            with open(readme, encoding="utf-8") as fh:
                migrado = fh.read()
            self.assertTrue(migrado.startswith(antes))
            self.assertTrue(migrado.endswith(depois))
            self.assertNotIn("lista antiga", migrado)
            self.assertIn("| Projeto | Descrição |", migrado)
            # Idempotência: rodar de novo com os mesmos dados não muda
            # um byte, e os projetos curados continuam presentes.
            self.assertEqual(self._rodar_portfolio(readme, repos), 0)
            with open(readme, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), migrado)
            for nome, _, _ in portfolio.CURATED:
                self.assertIn(nome, migrado)


class TestCaosDegradacao(unittest.TestCase):
    """Caos: falha injetada degrada sem escrita parcial."""

    def test_falha_de_rede_e_resposta_malformada_preservam_readme(self):
        falhas = [
            urllib.error.URLError("rede fora"),
            TimeoutError("tempo esgotado"),
            RuntimeError("HTTP 500 da API"),
            AttributeError("resposta malformada"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            readme = os.path.join(tmp, "README.md")
            original = f"antes\n{portfolio.START}\nseção boa\n{portfolio.END}\ndepois\n"
            for falha in falhas:
                with open(readme, "w", encoding="utf-8") as fh:
                    fh.write(original)
                orig_fetch, orig_argv = portfolio.fetch_repos, sys.argv
                try:
                    def explode(falha=falha):
                        raise falha
                    portfolio.fetch_repos = explode
                    sys.argv = ["prog", readme]
                    with contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(portfolio.main(), 1)
                finally:
                    portfolio.fetch_repos, sys.argv = orig_fetch, orig_argv
                with open(readme, encoding="utf-8") as fh:
                    self.assertEqual(fh.read(), original)

    def test_falha_parcial_no_card_preserva_svg_anterior(self):
        # Falha na segunda página ou na busca de linguagens: o card
        # antigo permanece byte a byte, sem arquivo parcial.
        with tempfile.TemporaryDirectory() as tmp:
            saida = os.path.join(tmp, "card.svg")
            with open(saida, "w", encoding="utf-8") as fh:
                fh.write("<svg>antigo</svg>\n")
            orig = (card.fetch_repos, card.api_get, card.OUT)
            try:
                card.OUT = saida
                card.fetch_repos = lambda token: [
                    {"fork": False, "languages_url": "https://api.github.com/x/languages"}
                ]

                def api_fora(url, token):
                    raise urllib.error.URLError("rede fora no meio")
                card.api_get = api_fora
                with self.assertRaises(urllib.error.URLError):
                    card.main()
            finally:
                card.fetch_repos, card.api_get, card.OUT = orig
            with open(saida, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "<svg>antigo</svg>\n")

    def test_paginacao_com_falha_na_segunda_pagina_aborta(self):
        chamadas = {"n": 0}

        def buscar(url, token):
            chamadas["n"] += 1
            if chamadas["n"] == 1:
                return [{"name": f"r{i}"} for i in range(100)]
            raise urllib.error.HTTPError(url, 502, "Bad Gateway", None, None)

        with self.assertRaises(urllib.error.HTTPError):
            card.fetch_repos(None, buscar=buscar)


class TestObservabilidade(unittest.TestCase):
    """Observabilidade: registro e código de saída dizem o que houve."""

    def test_registro_de_sucesso_e_de_falha(self):
        repos = [{"name": "projeto-novo",
                  "html_url": "https://github.com/ManoelVictorD/projeto-novo",
                  "description": "Descrição", "created_at": "2026-12-24",
                  "fork": False}]
        with tempfile.TemporaryDirectory() as tmp:
            readme = os.path.join(tmp, "README.md")
            with open(readme, "w", encoding="utf-8") as fh:
                fh.write(f"antes\n{portfolio.START}\nvelho\n{portfolio.END}\ndepois\n")
            orig_fetch, orig_argv = portfolio.fetch_repos, sys.argv
            try:
                portfolio.fetch_repos = lambda: repos
                sys.argv = ["prog", readme]
                saida = io.StringIO()
                with contextlib.redirect_stdout(saida):
                    self.assertEqual(portfolio.main(), 0)
                # O registro nomeia a contagem gerada, sem despejar dado.
                self.assertIn("projetos na seção", saida.getvalue())
                self.assertRegex(saida.getvalue(), r"\d+ projetos")

                def explode():
                    raise RuntimeError("API fora")
                portfolio.fetch_repos = explode
                erro = io.StringIO()
                with contextlib.redirect_stderr(erro):
                    self.assertEqual(portfolio.main(), 1)
                self.assertIn("ERRO", erro.getvalue())
                self.assertIn("Nada foi alterado", erro.getvalue())
            finally:
                portfolio.fetch_repos, sys.argv = orig_fetch, orig_argv

    def test_todo_job_tem_timeout_e_documento_de_incidente(self):
        # Falha de workflow é visível e limitada: todo job declara
        # timeout, e o caminho de incidente está documentado.
        pasta = os.path.join(RAIZ, ".github", "workflows")
        for nome in sorted(os.listdir(pasta)):
            if not nome.endswith(".yml"):
                continue
            with open(os.path.join(pasta, nome), encoding="utf-8") as fh:
                texto = fh.read()
            jobs = len(re.findall(r"^\s{4}runs-on:", texto, flags=re.M))
            timeouts = texto.count("timeout-minutes:")
            self.assertGreaterEqual(timeouts, jobs, nome)
        for documento in ("SLO.md", "INCIDENT-RESPONSE.md", "ROLLBACK.md"):
            caminho = os.path.join(RAIZ, "docs", documento)
            self.assertGreater(os.path.getsize(caminho), 100, documento)


class TestI18nPortugues(unittest.TestCase):
    """i18n: texto em português íntegro, sem mojibake, ida e volta."""

    def test_documentos_utf8_sem_mojibake(self):
        alvos = [os.path.join(RAIZ, "README.md")]
        pasta_docs = os.path.join(RAIZ, "docs")
        alvos += [os.path.join(pasta_docs, nome) for nome in sorted(os.listdir(pasta_docs))
                  if nome.endswith(".md")]
        for caminho in alvos:
            with open(caminho, encoding="utf-8") as fh:
                texto = fh.read()
            self.assertNotIn("\ufffd", texto, caminho)
            # Assinaturas clássicas de UTF-8 lido como Latin-1.
            for assinatura in ("Ã©", "Ã£", "Ã§", "Ã¡", "â€"):
                self.assertNotIn(assinatura, texto, caminho)
            self.assertEqual(unicodedata.normalize("NFC", texto), texto, caminho)

    def test_acentos_e_simbolos_sobrevivem_a_geracao(self):
        descricao = "Automação, governança e proteção de dados: ç ã é í ó ú à ê ô"
        tabela = portfolio.montar_tabela(
            [("Projeto Acentuação", "https://github.com/ManoelVictorD/x", descricao)]
        )
        self.assertIn(descricao, tabela)
        svg = card.gerar_svg([("Português", 100)], 100)
        ET.fromstring(svg)
        self.assertIn("Português: 100.0%", svg)
        self.assertIn("atualizado diariamente", svg)


if __name__ == "__main__":
    unittest.main()
