#!/usr/bin/env python3
"""Mutação dirigida (elevação 16/12/2026, camada Mutação da matriz A65).

Aplica mutantes nomeados nas cópias em memória dos geradores e exige que
a suíte de testes MATE cada um (teste falha com o mutante). Mutante vivo
= teste fraco = CI vermelho. Só stdlib, determinístico, sem tocar disco
do repositório (cópias em diretório temporário).
"""
import os
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (arquivo, trecho original, trecho mutado, o que o mutante simula)
MUTANTES = [
    ("scripts/generate-languages-card.py",
     "lang_seguro = escape_xml(lang_texto)",
     "lang_seguro = lang_texto",
     "SVG sem escape de XML (XSS/injeção de marcação)"),
    ("scripts/generate-languages-card.py",
     'if not str(url).startswith("https://api.github.com/"):',
     "if False:",
     "api_get sem allowlist de host (SSRF/vazamento de token)"),
    ("scripts/generate-portfolio-section.py",
     '.replace("|", "\\\\|")',
     "",
     "célula sem escape de pipe (quebra/injeção na tabela)"),
    ("scripts/generate-portfolio-section.py",
     'if not link.startswith("https://github.com/"):',
     "if False:",
     "link sem allowlist de host (link hostil no README)"),
    ("scripts/generate-portfolio-section.py",
     '.replace("<", "&lt;")',
     "",
     "HTML cru na célula (img onerror etc.)"),
    ("scripts/verificar_superficie_publica.py",
     'restante = texto.replace(URL_A49, "", 1)',
     "restante = texto",
     "superfície pública sem a permissão estreita da URL A49 exata"),
    ("scripts/verificar_superficie_publica.py",
     'if "canarytokens" in restante.lower():',
     "if False:",
     "superfície pública aceitando qualquer menção ao domínio do canário"),
]


def rodar_suite(diretorio: str) -> bool:
    # S603: argv fixo com o interpretador atual, sem entrada externa.
    proc = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=diretorio, capture_output=True, text=True, timeout=300,
    )
    return proc.returncode == 0


def main() -> int:
    vivos = []
    for arquivo, original, mutado, descricao in MUTANTES:
        with tempfile.TemporaryDirectory() as tmp:
            for nome in ("scripts", "tests"):
                shutil.copytree(os.path.join(RAIZ, nome), os.path.join(tmp, nome))
            shutil.copy(os.path.join(RAIZ, "README.md"), tmp)
            shutil.copy(os.path.join(RAIZ, "THREAT-MODEL.md"), tmp)
            os.makedirs(os.path.join(tmp, "docs"))
            for nome in ("THREAT-MODEL.md", "MANUTENCAO.md"):
                shutil.copy(os.path.join(RAIZ, "docs", nome),
                            os.path.join(tmp, "docs", nome))
            alvo = os.path.join(tmp, arquivo)
            with open(alvo, encoding="utf-8") as fh:
                fonte = fh.read()
            if original not in fonte:
                print(f"ERRO: trecho do mutante não encontrado em {arquivo}: {original!r}")
                return 2
            with open(alvo, "w", encoding="utf-8") as fh:
                fh.write(fonte.replace(original, mutado, 1))
            morto = not rodar_suite(tmp)
            print(f"{'MORTO' if morto else 'VIVO '} — {descricao}")
            if not morto:
                vivos.append(descricao)
    if vivos:
        print(f"FALHA: {len(vivos)} mutante(s) vivo(s) — teste fraco.")
        return 1
    print(f"OK: {len(MUTANTES)}/{len(MUTANTES)} mutantes mortos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
