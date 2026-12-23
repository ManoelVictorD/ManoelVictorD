"""ESP-17/18 (2026-12-21): gate lint/type no CI, exemplo executavel
na documentacao de manutencao e vereditos ESP-15 a ESP-21 registrados. Regressao da
varredura semanal que reprovou os dois departamentos neste repo.
"""
import os
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _ler(rel):
    with open(os.path.join(RAIZ, rel), encoding="utf-8") as fh:
        return fh.read()


class TestEsp17LintType(unittest.TestCase):
    def test_gate_ruff_e_mypy_no_ci(self):
        workflow = _ler(".github/workflows/test.yml")
        self.assertIn("ruff==0.12.3", workflow)
        self.assertIn("ruff check scripts tests", workflow)
        self.assertIn("mypy==1.20.2", workflow)
        self.assertIn("mypy scripts", workflow)
        self.assertIn("disallow_untyped_defs", _ler("mypy.ini"))
        self.assertIn('select = ["E9", "F", "B", "S", "UP"]', _ler("ruff.toml"))


class TestEsp18Documentacao(unittest.TestCase):
    def test_manutencao_tem_exemplo_executavel(self):
        readme = _ler("docs/MANUTENCAO.md")
        self.assertIn("python3 -m unittest discover -s tests", readme)
        self.assertIn("ruff check scripts tests", readme)
        self.assertIn("python3 scripts/generate-portfolio-section.py README.md", readme)
        self.assertIn("python3 scripts/generate-languages-card.py", readme)

    def test_especialistas_tem_vereditos_esp15_a_21(self):
        especialistas = _ler("docs/ESPECIALISTAS.md")
        for depto in ("ESP-15", "ESP-16", "ESP-17", "ESP-18", "ESP-19", "ESP-20", "ESP-21"):
            self.assertIn(depto, especialistas)


if __name__ == "__main__":
    unittest.main()
