# Rollback — ManoelVictorD

1. Identifique a última release/tag boa (GitHub Releases).
2. Restaure o artefato dela (Pages: redeploy do commit da tag;
   serviço: imagem/binário da release) sem tocar dado do usuário.
3. Verifique: demonstração abrindo, console limpo, suíte verde no
   commit restaurado.
4. Registre causa e correção no CHANGELOG antes de nova release.
Drill: exercitar este roteiro a cada release maior.
