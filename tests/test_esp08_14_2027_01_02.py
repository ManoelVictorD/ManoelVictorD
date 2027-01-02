"""Cobertura de instrucoes (ESP-14, ISTQB CTFL v4.0) sobre
violacoes de scripts/verificar_superficie_publica.py.

Inventario de instrucoes exercitadas: texto limpo sem violacao,
mencao proibida detectada, e a URL permitida aceita somente com
permitir_url_a49 ligado. Nivel aceito declarado antes da medicao:
toda instrucao listada executada ao menos uma vez nesta suite.
Cobertura de instrucoes nao prova correcao nem requisito presente.
"""
import importlib.util
import os
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")
_spec = importlib.util.spec_from_file_location(
    "verificar_superficie_publica_esp14",
    os.path.join(SCRIPTS, "verificar_superficie_publica.py"),
)
superficie = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(superficie)


class TestInstrucoesSuperficiePublica(unittest.TestCase):
    def test_texto_limpo_passa(self):
        self.assertEqual(
            superficie.violacoes("Perfil publico comum.\n", permitir_url_a49=True), []
        )

    def test_mencao_proibida_e_detectada(self):
        self.assertTrue(
            superficie.violacoes("controle canarytokens interno\n", permitir_url_a49=True)
        )

    def test_url_permitida_depende_da_chave(self):
        texto = superficie.URL_A49 + "\n"
        self.assertEqual(superficie.violacoes(texto, permitir_url_a49=True), [])
        self.assertTrue(superficie.violacoes(texto, permitir_url_a49=False))


if __name__ == "__main__":
    unittest.main()
