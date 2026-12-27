"""Instala a skill Arquitetura de Diretrizes de Projetos de IA no Claude Code (Mac, Windows e Linux)."""
import platform
import shutil
import sys
from datetime import datetime
from pathlib import Path

NOME = "arquitetura-de-diretrizes-de-projetos-de-ia"
ORIGEM = Path(__file__).resolve().parent
CASA = Path.home()
DESTINO = CASA / ".claude" / "skills" / NOME
COPIAS_DE_SEGURANCA = CASA / "Documents" / "backups-de-skills"
ITENS_DA_SKILL = ["SKILL.md", "LICENSE", "references", "scripts", "evals"]


def instalar():
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")

    sistema = {"Darwin": "Mac", "Windows": "Windows", "Linux": "Linux"}.get(platform.system())
    if sistema is None:
        sys.exit("Sistema não reconhecido: " + platform.system())
    print("Sistema encontrado:", sistema)

    faltando = [item for item in ITENS_DA_SKILL if not (ORIGEM / item).exists()]
    if faltando:
        sys.exit("Faltam arquivos nesta pasta: " + ", ".join(faltando))

    if ORIGEM == DESTINO.resolve():
        print("A skill já está instalada nesta pasta. Nada a fazer.")
        return

    if DESTINO.exists():
        COPIAS_DE_SEGURANCA.mkdir(parents=True, exist_ok=True)
        copia = COPIAS_DE_SEGURANCA / f"{NOME}-{datetime.now():%Y%m%d-%H%M%S-%f}"
        shutil.move(str(DESTINO), str(copia))
        print("A versão anterior foi guardada em:", copia)

    DESTINO.mkdir(parents=True)
    ignorar = shutil.ignore_patterns("__pycache__", ".DS_Store")
    for item in ITENS_DA_SKILL:
        origem = ORIGEM / item
        if origem.is_dir():
            shutil.copytree(origem, DESTINO / item, ignore=ignorar)
        else:
            shutil.copy2(origem, DESTINO / item)

    print("PRONTO. Skill instalada em:", DESTINO)
    print("Abra uma conversa nova no Claude Code e peça: quero travas neste projeto")


if __name__ == "__main__":
    instalar()
