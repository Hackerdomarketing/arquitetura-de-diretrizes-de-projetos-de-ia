#!/usr/bin/env python3
"""Inventário rápido de candidatos a evidência de governança num projeto.

Isto é um inventário de candidatos, não um veredito. A força do sinal diz onde
olhar, nunca que o pilar existe: quem decide é a leitura do arquivo.

Uso:
    auditar.py <projeto> [--json] [--max-arquivos N] [--profundidade N]

Saída: um bloco por pilar com candidatos e força do sinal (forte, fraco, nenhum).

Nunca entram como evidência: pastas confidenciais, documentos binários (pdf,
docx, planilha, imagem, áudio), comprovantes de pagamento e contratos jurídicos.
Um comprovante de conferência só tem sinal forte se o texto trouxer `rodada`,
`hash` ou `sha256`.

Chamar pelo caminho completo da skill:
    Mac/Linux: python3 ~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/auditar.py <projeto>
    Windows:   py -3 (ou python) com o mesmo caminho dentro da pasta do usuário
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

IGNORAR = {
    ".git", "node_modules", "dist", "build", "out", ".venv", "venv", "__pycache__",
    ".next", "target", "vendor", "coverage", ".archify", ".pytest_cache",
    ".mypy_cache", ".tox", ".gradle", ".idea", ".vscode", ".cache", "site-packages",
    "_arquivos-confidenciais-fora-do-github", "_confidencial-cliente",
    "arquivo-morto-versoes-antigas",
}

DOCUMENTOS_BINARIOS = {
    ".pdf", ".doc", ".docx", ".odt", ".xls", ".xlsx", ".ppt", ".pptx", ".zip",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp3", ".wav", ".m4a", ".mp4", ".mov",
}
NOME_FINANCEIRO = re.compile(r"(pagamento|comprovante|extrato|boleto|nota-fiscal|fatura)", re.IGNORECASE)
MARCAS_DE_CONTRATO_JURIDICO = re.compile(r"\b(contratante|contratad[ao]|cl[aá]usula|cnpj|cpf)\b", re.IGNORECASE)
MARCAS_DE_COMPROVANTE = re.compile(r"(rodada|hash|sha-?256)", re.IGNORECASE)
CONTRATO_DO_PROJETO = "contrato-do-resultado.md"
NOME_DE_RECIBO = re.compile(r"(-recibo-rodada-\d+.*|^recibos-\d{4}-\d{2})\.(md|txt|json)$", re.IGNORECASE)
# Peça de conteúdo ou etapa numerada (-1-, -2-...): pode falar de recibo, mas não é um.
NOME_DE_PECA = re.compile(r"-(roteiro|legenda)\.(md|txt)$", re.IGNORECASE)
NOME_DE_ETAPA = re.compile(r"-\d-")

PADROES = {
    "contrato": {
        "forte": r"(schema|contract|contrato|openapi|swagger)[._-]?\.(json|ya?ml|ts|py)$|(^|/)(schemas?|contracts?)/|(^|/)contrato[^/]*\.md$",
        "fraco": r"(spec|especificacao|protocol|protocolo|types?)\.(json|ya?ml|ts|py|md)$",
    },
    "caminho-unico": {
        "forte": r"(^|/)(finalize|verify|ship|release|check-all|conferir|entregar)[^/]*\.(sh|mjs|js|py|ts|ps1)$|(^|/)\.claude/commands/[^/]+\.md$",
        "fraco": r"(^|/)(Makefile|justfile|Taskfile\.ya?ml|package\.json|pyproject\.toml)$",
    },
    "portoes": {
        "forte": r"(^|/)(tests?|spec|__tests__|ferramentas-de-verificacao)/|(^|/)conferir[^/]*\.py$|\.github/workflows/|\.gitlab-ci\.yml$|Jenkinsfile$|\.circleci/config\.ya?ml$|azure-pipelines\.ya?ml$",
        "fraco": r"(^|/)(test|spec|check|validate|verify)[^/]*\.(py|js|mjs|ts|sh)$|(eslint|ruff|flake8|pylint|prettier|lint)[._-]?\w*\.(json|toml|ya?ml|ini|cfg)$",
    },
    "ambiente-real": {
        "forte": r"(e2e|integration|integracao|integra|browser|playwright|puppeteer|cypress|selenium|webdriver|smoke)",
        "fraco": r"(^|/)(docker-compose\w*\.ya?ml|Dockerfile\w*|fixtures?)/?",
    },
    "recibo": {
        "forte": r"(receipt|recibo|evidence|evidencia|provenance|audit|auditoria)",
        "fraco": r"(manifest|report|relatorio|summary|resumo)\.(json|md|txt)$",
    },
}

PROVAS_TEXTO = {
    "limite-reparo": {
        "arquivos": r"(contract|contrato|guide|guia|delivery|entrega|runbook|contributing|readme|skill|agents|claude)\.(md|txt)$|contrato[^/]*\.md$",
        "padrao": r"(limite de reparo|repair limit|dois reparos|2 tentativas iguais|7 rotas|sete rotas|two focused repairs|escalon|escalat|tentativas m[aá]ximas)",
    },
    "resposta": {
        "arquivos": r"(skill|agents|claude|readme|contributing|output|saida)\.(md|txt)$|contrato[^/]*\.md$",
        "padrao": r"(verificado|verified|aprovado|approved|revis[aã]o visual|visual review|never claim|n[aã]o afirmar|n[aã]o recitar)",
    },
}

MAX_PROVA_BYTES = 300_000
MAX_PROVA_ARQUIVOS = 300


def coletar(raiz, max_arquivos, profundidade):
    arquivos = []
    for pasta, subpastas, nomes in os.walk(raiz):
        subpastas[:] = [s for s in subpastas if s not in IGNORAR]
        rel_pasta = Path(pasta).relative_to(raiz)
        if len(rel_pasta.parts) > profundidade:
            subpastas[:] = []
            continue
        for nome in nomes:
            arquivos.append(Path(pasta) / nome)
            if len(arquivos) >= max_arquivos:
                return arquivos, True
    return arquivos, False


def rel(caminho, raiz):
    # Sempre com "/", para os padrões valerem também no Windows.
    try:
        return caminho.relative_to(raiz).as_posix()
    except ValueError:
        return caminho.as_posix()


def ler_texto(caminho):
    try:
        if caminho.stat().st_size > MAX_PROVA_BYTES:
            return ""
        return caminho.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def serve_de_evidencia(caminho, raiz):
    """Fora: binários, papelada financeira, contrato jurídico e o próprio estado."""
    if caminho.name.lower() == CONTRATO_DO_PROJETO:
        return True  # é sempre o contrato do projeto, mesmo com CNPJ no rodapé
    if caminho.suffix.lower() in DOCUMENTOS_BINARIOS:
        return False
    # Recibo de um item como "extrato de canela" não é papelada financeira.
    if NOME_FINANCEIRO.search(caminho.name) and not NOME_DE_RECIBO.search(caminho.name):
        return False
    partes = [p.lower() for p in caminho.relative_to(raiz).parts]
    if ".governanca" in partes and caminho.name == "estado.json":
        return False
    extensao = caminho.suffix.lower()
    if extensao in (".md", ".txt"):
        if "contratos" in partes[:-1]:
            return False
        if "contrato" in caminho.name.lower():
            marcas = {m.lower() for m in MARCAS_DE_CONTRATO_JURIDICO.findall(ler_texto(caminho))}
            if len(marcas) >= 2:
                return False
    return True


def pode_ser_recibo(nome):
    if NOME_DE_PECA.search(nome):
        return False
    return bool(NOME_DE_RECIBO.search(nome)) or not NOME_DE_ETAPA.search(nome)


def sinais_nome(arquivos, raiz, padroes):
    fortes, fracos = [], []
    for caminho in arquivos:
        texto = rel(caminho, raiz)
        if padroes is PADROES["recibo"] and not pode_ser_recibo(caminho.name):
            continue
        if re.search(padroes["forte"], texto, re.IGNORECASE):
            if padroes is PADROES["recibo"] and not (
                    caminho.is_file() and MARCAS_DE_COMPROVANTE.search(ler_texto(caminho))):
                fracos.append(texto)
            else:
                fortes.append(texto)
        elif re.search(padroes["fraco"], texto, re.IGNORECASE):
            fracos.append(texto)
    return fortes, fracos


def sinais_comando(raiz, padrao):
    """Scripts de package.json e alvos de Makefile cujo nome casa com o padrão."""
    encontrados = []
    pkg = raiz / "package.json"
    if pkg.exists():
        try:
            scripts = json.loads(pkg.read_text(encoding="utf-8")).get("scripts", {})
            for nome in scripts:
                if padrao.search(nome):
                    encontrados.append(f"package.json#{nome}")
        except (json.JSONDecodeError, OSError):
            pass
    try:
        # Listar a pasta evita contar o mesmo Makefile duas vezes em disco que ignora maiúsculas.
        presentes = {item.name for item in raiz.iterdir()}
    except OSError:
        presentes = set()
    for nome in ("Makefile", "makefile", "justfile"):
        alvo = raiz / nome
        if nome in presentes:
            try:
                for linha in alvo.read_text(encoding="utf-8", errors="ignore").splitlines()[:400]:
                    m = re.match(r"^([A-Za-z0-9_.-]+):", linha)
                    if m and padrao.search(m.group(1)):
                        encontrados.append(f"{nome}#{m.group(1)}")
            except OSError:
                pass
    return encontrados


COMANDO_UNICO = re.compile(r"(finalize|verify|ship|check|validate|release|conferir|entregar)", re.IGNORECASE)
# Rodar testes é um portão da cadeia, não o comando que faz a entrega inteira.
COMANDO_DE_PORTAO = re.compile(r"(test|lint)", re.IGNORECASE)


def sinais_texto(arquivos, raiz, prova):
    padrao_arq = re.compile(prova["arquivos"], re.IGNORECASE)
    padrao_txt = re.compile(prova["padrao"], re.IGNORECASE)
    achados, lidos = [], 0
    for caminho in arquivos:
        if lidos >= MAX_PROVA_ARQUIVOS:
            break
        if not padrao_arq.search(caminho.name):
            continue
        try:
            if caminho.stat().st_size > MAX_PROVA_BYTES:
                continue
            conteudo = caminho.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        lidos += 1
        for i, linha in enumerate(conteudo.splitlines(), start=1):
            if padrao_txt.search(linha):
                achados.append(f"{rel(caminho, raiz)}:{i}")
                break
    return achados


def auditar(raiz, max_arquivos, profundidade):
    arquivos, truncado = coletar(raiz, max_arquivos, profundidade)
    arquivos = sorted(a for a in arquivos if serve_de_evidencia(a, raiz))
    resultado = {}
    for pilar, padroes in PADROES.items():
        fortes, fracos = sinais_nome(arquivos, raiz, padroes)
        if pilar == "caminho-unico":
            fortes += sinais_comando(raiz, COMANDO_UNICO)
        if pilar == "portoes":
            fortes += sinais_comando(raiz, COMANDO_DE_PORTAO)
        resultado[pilar] = {
            "forca": "forte" if fortes else ("fraco" if fracos else "nenhum"),
            "candidatos": (fortes + fracos)[:12],
            "total": len(fortes) + len(fracos),
        }
    for pilar, prova in PROVAS_TEXTO.items():
        achados = sinais_texto(arquivos, raiz, prova)
        resultado[pilar] = {
            "forca": "fraco" if achados else "nenhum",
            "candidatos": achados[:12],
            "total": len(achados),
            "nota": "sinal por texto: a presença da palavra não prova que a regra é seguida",
        }
    return resultado, len(arquivos), truncado


def main():
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Inventário de candidatos a evidência de governança.")
    parser.add_argument("projeto")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--max-arquivos", type=int, default=20000)
    parser.add_argument("--profundidade", type=int, default=12)
    args = parser.parse_args()

    raiz = Path(args.projeto).expanduser().resolve()
    if not raiz.is_dir():
        print(f"erro: {raiz} não é um diretório", file=sys.stderr)
        sys.exit(1)

    resultado, total, truncado = auditar(raiz, args.max_arquivos, args.profundidade)
    if args.json:
        print(json.dumps({"projeto": str(raiz), "arquivos_lidos": total,
                          "truncado": truncado, "pilares": resultado},
                         ensure_ascii=False, indent=2))
        return

    print(f"# Inventário de governança: {raiz.name}")
    print(f"{total} arquivos considerados{' (truncado)' if truncado else ''}")
    print()
    print("Candidato não é veredito: confirmar lendo o arquivo.")
    print()
    for pilar, dados in resultado.items():
        print(f"## {pilar}  — sinal {dados['forca']} ({dados['total']} candidato(s))")
        for c in dados["candidatos"]:
            print(f"- {c}")
        if dados.get("nota"):
            print(f"  nota: {dados['nota']}")
        print()


if __name__ == "__main__":
    main()
