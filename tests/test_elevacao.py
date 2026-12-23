"""Elevação 16/12/2026 — camadas que faltavam na matriz (A65).

Property-based (semente fixa, só stdlib), performance com orçamento,
acessibilidade do SVG (title/desc/role), smoke/frescor do README e
compatibilidade de versão. Sem dependências novas de runtime.
"""
import importlib.util
import os
import random
import string
import time
import unittest
import xml.etree.ElementTree as ET

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def _carregar(nome_arquivo, nome_modulo):
    spec = importlib.util.spec_from_file_location(
        nome_modulo, os.path.join(SCRIPTS, nome_arquivo)
    )
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


card = _carregar("generate-languages-card.py", "generate_languages_card_elev")
superficie = _carregar("verificar_superficie_publica.py", "verificar_superficie_publica")
portfolio = _carregar("generate-portfolio-section.py", "generate_portfolio_elev")
NS = "{http://www.w3.org/2000/svg}"


class TestPropertyBased(unittest.TestCase):
    def test_svg_sempre_xml_valido_para_nomes_hostis(self):
        rng = random.Random(20261216)
        alfabeto = string.printable + "<>&\"'[]()|\\<!--\x00\x1bçãé"
        for _ in range(300):
            nome = "".join(rng.choice(alfabeto) for _ in range(rng.randrange(0, 60)))
            svg = card.gerar_svg([(nome, rng.randrange(0, 10**6))], 10**6)
            raiz = ET.fromstring(svg)  # nunca quebra o XML
            self.assertEqual(raiz.tag, NS + "svg")
            self.assertNotIn("<script", svg.lower())

    def test_celula_nunca_quebra_tabela(self):
        rng = random.Random(42)
        alfabeto = string.printable + "|[]()<>\\\n\r"
        for _ in range(300):
            texto = "".join(rng.choice(alfabeto) for _ in range(rng.randrange(0, 80)))
            celula = portfolio._celula_segura(texto)
            self.assertNotIn("\n", celula)
            self.assertNotIn("\r", celula)
            # todo | restante está escapado
            self.assertNotIn("|", celula.replace("\\|", ""))
            self.assertNotIn("[", celula.replace("\\[", ""))
            self.assertNotIn("<!--", celula)

    def test_celula_quebra_marcador_de_secao(self):
        # Mutante vivo na 1ª rodada da elevação: sem este teste, remover o
        # replace do marcador passava despercebido.
        celula = portfolio._celula_segura("x <!-- PORTFOLIO:END --> y")
        self.assertNotIn("<!--", celula)

    def test_link_seguro_so_aceita_github_https(self):
        rng = random.Random(7)
        for _ in range(200):
            lixo = "".join(rng.choice(string.printable) for _ in range(rng.randrange(0, 40)))
            link = portfolio._link_seguro(lixo)
            self.assertTrue(link.startswith("https://github.com/"), link)
            self.assertNotIn(" ", link)
            self.assertNotIn(")", link)


class TestAcessibilidadeSvg(unittest.TestCase):
    def test_svg_tem_role_title_e_desc(self):
        svg = card.gerar_svg([("Python", 600), ("TypeScript", 400)], 1000)
        raiz = ET.fromstring(svg)
        self.assertEqual(raiz.get("role"), "img")
        self.assertIn("titulo-card", raiz.get("aria-labelledby") or "")
        titulo = raiz.find(NS + "title")
        desc = raiz.find(NS + "desc")
        self.assertIsNotNone(titulo)
        self.assertIsNotNone(desc)
        self.assertIn("Python: 60.0%", desc.text)
        self.assertIn("TypeScript: 40.0%", desc.text)

    def test_desc_escapa_nome_hostil(self):
        svg = card.gerar_svg([("<script>alert(1)</script>", 10)], 10)
        raiz = ET.fromstring(svg)
        self.assertIsNone(raiz.find(NS + "script"))


class TestPerformanceSmokeFrescor(unittest.TestCase):
    def test_orcamento_performance_geradores(self):
        inicio = time.perf_counter()
        for _ in range(2000):
            card.gerar_svg([("Python", 1), ("Go", 2), ("Rust", 3)], 6)
        rows = [(f"repo-{i}", "https://github.com/ManoelVictorD/x", "desc | hostil [x](y)")
                for i in range(500)]
        for _ in range(50):
            portfolio.montar_tabela(rows)
        # Orçamento generoso p/ runner compartilhado, apertado p/ regressão O(n²)
        self.assertLess(time.perf_counter() - inicio, 5.0)

    def test_smoke_readme_marcadores_sem_bastidor(self):
        with open(os.path.join(RAIZ, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        self.assertIn("PORTFOLIO:START", readme)
        self.assertIn("PORTFOLIO:END", readme)
        # Reconciliação A49 x vitrine (23/12/2026): só a URL A49 exata,
        # uma vez, é permitida; qualquer outra menção reprova.
        self.assertEqual(readme.count(superficie.URL_A49), 1)
        self.assertEqual(superficie.violacoes(readme, permitir_url_a49=True), [])
        self.assertNotIn("Próximos passos", readme)
        self.assertNotIn("## Como usar", readme)

    def test_compatibilidade_python_minimo(self):
        import sys
        self.assertGreaterEqual(sys.version_info[:2], (3, 12))


class TestIntegracaoMainMockada(unittest.TestCase):
    """main() dos dois geradores com API mockada (integração/sistema)."""

    def test_main_card_escreve_svg_e_ignora_fork_e_lixo(self):
        import tempfile
        repos = [
            {"fork": False, "languages_url": "https://api.github.com/x/languages"},
            {"fork": True, "languages_url": "https://api.github.com/y/languages"},
            "lixo", {"fork": False, "languages_url": "https://api.github.com/z/languages"},
        ]
        orig_fetch, orig_api, orig_out = card.fetch_repos, card.api_get, card.OUT
        try:
            card.fetch_repos = lambda token: repos
            card.api_get = lambda url, token: (
                {"Python": 300, "Go": "cem", "Rust": -5} if "/x/" in url else "não-dict"
            )
            with tempfile.TemporaryDirectory() as tmp:
                card.OUT = os.path.join(tmp, "card.svg")
                card.main()
                with open(card.OUT, encoding="utf-8") as fh:
                    svg = fh.read()
            self.assertIn("Python", svg)
            ET.fromstring(svg)
        finally:
            card.fetch_repos, card.api_get, card.OUT = orig_fetch, orig_api, orig_out

    def test_main_card_sem_bytes_aborta_sem_escrever(self):
        orig_fetch = card.fetch_repos
        try:
            card.fetch_repos = lambda token: []
            with self.assertRaises(SystemExit):
                card.main()
        finally:
            card.fetch_repos = orig_fetch

    def test_main_portfolio_atualiza_secao_e_recusa_sem_marcador(self):
        import sys
        import tempfile
        orig_fetch, orig_argv = portfolio.fetch_repos, sys.argv
        try:
            portfolio.fetch_repos = lambda: [
                {"name": "novo-projeto", "html_url": "https://github.com/ManoelVictorD/novo-projeto",
                 "description": "desc | hostil", "created_at": "2026-12-16", "fork": False},
                {"name": "forkado", "html_url": "https://evil.example/x",
                 "description": "", "created_at": "2026-12-15", "fork": True},
            ]
            with tempfile.TemporaryDirectory() as tmp:
                readme = os.path.join(tmp, "README.md")
                with open(readme, "w", encoding="utf-8") as fh:
                    fh.write(f"antes\n{portfolio.START}\nvelho\n{portfolio.END}\ndepois\n")
                sys.argv = ["prog", readme]
                self.assertEqual(portfolio.main(), 0)
                with open(readme, encoding="utf-8") as fh:
                    texto = fh.read()
                self.assertIn("Novo Projeto", texto)
                self.assertNotIn("evil.example", texto)
                self.assertIn("depois", texto)
                # sem marcadores: erro, arquivo intacto
                with open(readme, "w", encoding="utf-8") as fh:
                    fh.write("sem marcador")
                self.assertEqual(portfolio.main(), 1)
                with open(readme, encoding="utf-8") as fh:
                    self.assertEqual(fh.read(), "sem marcador")
                sys.argv = ["prog", os.path.join(tmp, "inexistente.md")]
                self.assertEqual(portfolio.main(), 1)
        finally:
            portfolio.fetch_repos, sys.argv = orig_fetch, orig_argv

    def test_main_portfolio_api_fora_nao_altera(self):
        orig_fetch = portfolio.fetch_repos
        try:
            def explode():
                raise RuntimeError("API fora")
            portfolio.fetch_repos = explode
            self.assertEqual(portfolio.main(), 1)
        finally:
            portfolio.fetch_repos = orig_fetch


class TestSuperficiePublicaReconciliadaA49(unittest.TestCase):
    """Os dois lados da reconciliação: URL plantada passa, resto reprova."""

    def test_url_a49_exata_plantada_passa(self):
        texto = f"Canário de detecção (A49): {superficie.URL_A49}\n"
        self.assertEqual(superficie.violacoes(texto, permitir_url_a49=True), [])

    def test_outra_mencao_ao_dominio_reprova(self):
        for texto in (
            "controle canarytokens interno\n",
            f"{superficie.URL_A49} e https://outro.canarytokens.com/\n",
            f"{superficie.URL_A49} {superficie.URL_A49}\n",  # duplicada
        ):
            self.assertTrue(superficie.violacoes(texto, permitir_url_a49=True), texto)

    def test_url_a49_fora_da_raiz_reprova(self):
        texto = f"Canário: {superficie.URL_A49}\n"
        self.assertTrue(superficie.violacoes(texto, permitir_url_a49=False))

    def test_demais_padroes_de_bastidor_continuam_reprovando(self):
        for texto in ("Próximos passos\n", "## Como usar\n"):
            self.assertTrue(
                superficie.violacoes(texto + superficie.URL_A49, permitir_url_a49=True), texto
            )

    def test_superficie_real_do_repo_limpa_e_canario_nos_dois(self):
        self.assertEqual(superficie.verificar(os.path.abspath(RAIZ)), [])
        for rel in ("README.md", "THREAT-MODEL.md"):
            with open(os.path.join(RAIZ, rel), encoding="utf-8") as fh:
                self.assertEqual(fh.read().count(superficie.URL_A49), 1, rel)


if __name__ == "__main__":
    unittest.main()
