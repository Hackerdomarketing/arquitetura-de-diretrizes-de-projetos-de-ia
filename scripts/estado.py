#!/usr/bin/env python3
"""Checklist de governança de um projeto: o estado que sobrevive entre turnos.

Sem estado persistido, o agente pergunta de novo o que já perguntou, esquece o
que a pessoa decidiu e não sabe dizer quanto do mínimo já existe.

Uso:
    estado.py init <projeto> --objetivo "..." --pronto "..."
    estado.py marcar <projeto> <pilar> <status> [--evidencia "..."] [--nota "..."]
    estado.py pergunta <projeto> --texto "..." [--pilar <id>]
    estado.py responder <projeto> <id> --resposta "..."
    estado.py decisao <projeto> --texto "..."
    estado.py relatorio <projeto> [--json]
    estado.py listar

Pilares: contrato, caminho-unico, portoes, ambiente-real, recibo, limite-reparo, resposta
Status:  desconhecido, existe, parcial, ausente, nao-se-aplica

O estado fica em <projeto>/.governanca/estado.json, que NÃO vai para o GitHub:
o script acrescenta `.governanca/` ao .gitignore do projeto. Nunca grave senha,
documento ou dado pessoal nos textos.

A evidência é `arquivo:linha` (relativo ao projeto); o script recusa arquivo que
não existe, arquivo vazio, linha além do fim e arquivo de pasta confidencial.
`nao-se-aplica` só entra com o sim do dono (--confirmado-pelo-dono); o
relatório deixa de cobrar o que ficou de fora.

Chamar pelo caminho completo da skill, de qualquer pasta:
    Mac/Linux: python3 ~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/estado.py ...
    Windows:   py -3 "%USERPROFILE%\\.claude\\skills\\arquitetura-de-diretrizes-de-projetos-de-ia\\scripts\\estado.py" ...
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

PILARES = [
    ("contrato", "Contrato do resultado"),
    ("caminho-unico", "Caminho único de entrega"),
    ("portoes", "Portões em cadeia"),
    ("ambiente-real", "Portão no ambiente real"),
    ("recibo", "Recibo preso aos bytes"),
    ("limite-reparo", "Limite de reparo"),
    ("resposta", "Regra de resposta"),
]

STATUS = ["desconhecido", "existe", "parcial", "ausente", "nao-se-aplica"]

NOMES = dict(PILARES)

# Nomes em linguagem simples, para o relatório que a pessoa lê.
NOMES_SIMPLES = {
    "contrato": "Regra escrita do que é um resultado certo",
    "caminho-unico": "Um só comando para conferir e entregar",
    "portoes": "Conferências em fila, que param no primeiro erro",
    "ambiente-real": "Teste no lugar onde o resultado vai ser usado",
    "recibo": "Recibo do que foi conferido",
    "limite-reparo": "Limite de tentativas de conserto",
    "resposta": "Resposta honesta (conferido não é o mesmo que aprovado)",
}

PASTAS_CONFIDENCIAIS = {"_arquivos-confidenciais-fora-do-github", "_confidencial-cliente"}
LINHAS_QUE_JA_PROTEGEM = {".governanca", ".governanca/", "/.governanca", "/.governanca/", "**/.governanca/"}
ORDEM = [p for p, _ in PILARES]


def agora():
    return datetime.now().isoformat(timespec="seconds")


def caminho_estado(projeto):
    return Path(projeto).expanduser().resolve() / ".governanca" / "estado.json"


def erro(mensagem):
    print(f"erro: {mensagem}", file=sys.stderr)
    sys.exit(1)


def carregar(projeto):
    caminho = caminho_estado(projeto)
    if not caminho.exists():
        erro(f"estado não existe em {caminho}. Rode primeiro: estado.py init {projeto} ...")
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        erro(f"estado corrompido em {caminho}: {exc}")


def proteger_do_github(projeto):
    """Garante que .governanca/ esteja no .gitignore. Avisa quando muda algo."""
    raiz = Path(projeto).expanduser().resolve()
    repositorio = next((p for p in (raiz, *raiz.parents) if (p / ".git").exists()), None)
    candidatos = [raiz]
    if repositorio:
        candidatos = [raiz, *raiz.parents]
        candidatos = candidatos[: candidatos.index(repositorio) + 1]
    existentes = [p / ".gitignore" for p in candidatos if (p / ".gitignore").is_file()]
    for arquivo in existentes:
        linhas = arquivo.read_text(encoding="utf-8", errors="ignore").splitlines()
        if any(linha.strip() in LINHAS_QUE_JA_PROTEGEM for linha in linhas):
            return
    if existentes:
        alvo = existentes[0]
    else:
        # Mesmo sem Git: a pasta pode virar repositório depois.
        alvo = raiz / ".gitignore"
    anterior = alvo.read_bytes() if alvo.exists() else b""
    separador = b"" if not anterior or anterior.endswith(b"\n") else b"\n"
    alvo.write_bytes(anterior + separador + b".governanca/\n")
    print(f"aviso: acrescentei `.governanca/` em {alvo} para o estado não ir para o GitHub")


def avisar_dado_sensivel(*textos):
    padrao = re.compile(r"(\d{3}\.\d{3}\.\d{3}-\d{2}|(senha|password|token)\s*[:=]\s*\S+)", re.IGNORECASE)
    if any(texto and padrao.search(texto) for texto in textos):
        print("aviso: o texto parece ter senha ou CPF. Não grave dado sensível no estado; "
              "apague e registre sem o valor.", file=sys.stderr)


def validar_evidencia(projeto, evidencia):
    """Confere `arquivo:linha` contra o disco e devolve no formato relativo."""
    raiz = Path(projeto).expanduser().resolve()
    achado = re.match(r"^(.+):(\d+)(?:-(\d+))?$", evidencia.strip())
    if not achado:
        erro(f"evidência '{evidencia}' não está no formato arquivo:linha (ex.: schemas/x.json:1)")
    texto_caminho, inicio, fim = achado.group(1), int(achado.group(2)), achado.group(3)
    fim = int(fim) if fim else inicio
    arquivo = Path(texto_caminho).expanduser()
    if not arquivo.is_absolute():
        arquivo = raiz / arquivo
    arquivo = arquivo.resolve()
    try:
        relativo = arquivo.relative_to(raiz)
    except ValueError:
        erro(f"evidência fora do projeto: {texto_caminho}")
    if PASTAS_CONFIDENCIAIS & set(relativo.parts):
        erro("evidência dentro de pasta confidencial não pode ser citada")
    if not arquivo.is_file():
        erro(f"evidência não encontrada: {relativo.as_posix()} não existe no projeto")
    linhas = arquivo.read_bytes().splitlines()
    if not any(linha.strip() for linha in linhas):
        erro(f"evidência vazia: {relativo.as_posix()} não tem conteúdo")
    if inicio < 1 or fim < inicio or fim > len(linhas):
        erro(f"linha inexistente: {relativo.as_posix()} tem {len(linhas)} linha(s), "
             f"a evidência pede {evidencia.rsplit(':', 1)[1]}")
    sufixo = f"{inicio}-{fim}" if fim != inicio else str(inicio)
    return f"{relativo.as_posix()}:{sufixo}"


def salvar(projeto, estado):
    caminho = caminho_estado(projeto)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    proteger_do_github(projeto)
    # Só o nome da pasta: o caminho completo revela o nome do usuário do computador.
    estado["projeto"] = Path(projeto).expanduser().resolve().name
    estado["atualizado_em"] = agora()
    caminho.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return caminho


def pilar_valido(pilar):
    if pilar not in NOMES:
        erro(f"pilar desconhecido: {pilar}. Opções: {', '.join(ORDEM)}")


def resumo(estado):
    pilares = estado.get("pilares", {})
    aplicaveis = [p for p in ORDEM if pilares.get(p, {}).get("status") != "nao-se-aplica"]
    cobertos = [p for p in aplicaveis if pilares.get(p, {}).get("status") == "existe"]
    pendentes = [p for p in ORDEM if pilares.get(p, {}).get("status") in ("parcial", "ausente")]
    desconhecidos = [p for p in ORDEM if pilares.get(p, {}).get("status", "desconhecido") == "desconhecido"]
    abertas = [q for q in estado.get("perguntas", []) if q.get("status") == "aberta"]
    cobertura = round(100 * len(cobertos) / len(aplicaveis)) if aplicaveis else 0
    return {
        "aplicaveis": len(aplicaveis),
        "cobertos": len(cobertos),
        "cobertura_pct": cobertura,
        "pendentes": pendentes,
        "desconhecidos": desconhecidos,
        "perguntas_abertas": len(abertas),
        "decisoes": len(estado.get("decisoes", [])),
    }


def proxima_acao(estado, r):
    if not estado.get("objetivo") or not estado.get("criterio_de_pronto"):
        return "Etapa 0: perguntar o objetivo e o que é pronto, antes de qualquer leitura."
    def nomes(ids):
        return "; ".join(NOMES_SIMPLES[p] for p in ids)

    if r["desconhecidos"]:
        return (f"Etapas 1 e 2: ler o projeto e diagnosticar {len(r['desconhecidos'])} item(ns) "
                f"ainda não olhado(s): {nomes(r['desconhecidos'])}.")
    if r["pendentes"]:
        return (f"Etapa 4: corrigir TODAS as {len(r['pendentes'])} lacuna(s), em sequência, "
                f"nesta ordem: {nomes(r['pendentes'])}. Nenhuma fica para depois sem "
                f"autorização da pessoa.")
    sem_sim = [p for p in ORDEM
               if estado.get("pilares", {}).get(p, {}).get("status") == "nao-se-aplica"
               and not estado["pilares"][p].get("confirmado_pelo_dono")]
    if sem_sim:
        return f"Perguntar ao dono se pode mesmo ficar de fora: {nomes(sem_sim)}."
    if r["perguntas_abertas"]:
        return f"Etapa 4: retomar {r['perguntas_abertas']} pergunta(s) aberta(s) à pessoa."
    return "Etapa 5: prova de fogo com agente novato, sem contexto."


def cmd_init(args):
    caminho = caminho_estado(args.projeto)
    if caminho.exists() and not args.forcar:
        erro(f"estado já existe em {caminho}. Use --forcar para reiniciar do zero.")
    if not Path(args.projeto).expanduser().is_dir():
        erro(f"a pasta do projeto não existe: {args.projeto}")
    avisar_dado_sensivel(args.objetivo, args.pronto)
    estado = {
        "versao": 1,
        "projeto": None,
        "objetivo": args.objetivo,
        "criterio_de_pronto": args.pronto,
        "criado_em": agora(),
        "atualizado_em": agora(),
        "pilares": {
            p: {"status": "desconhecido", "evidencia": None, "nota": None, "atualizado_em": None}
            for p in ORDEM
        },
        "perguntas": [],
        "decisoes": [],
    }
    salvar(args.projeto, estado)
    print(f"estado criado em {caminho}")
    print("próximo passo: Etapa 1, ler o projeto e rodar auditar.py")


def cmd_marcar(args):
    pilar_valido(args.pilar)
    if args.status not in STATUS:
        erro(f"status inválido: {args.status}. Opções: {', '.join(STATUS)}")
    if args.status in ("existe", "parcial") and not args.evidencia:
        erro("status existe ou parcial exige --evidencia com caminho e linha. Sem evidência, não foi lido.")
    if args.status == "nao-se-aplica" and not (args.confirmado_pelo_dono or "").strip():
        erro('nao-se-aplica exige o sim do dono: pergunte e repita com --confirmado-pelo-dono "o que ele respondeu"')
    estado = carregar(args.projeto)
    evidencias = [validar_evidencia(args.projeto, e) for e in args.evidencia or []]
    avisar_dado_sensivel(args.nota, args.confirmado_pelo_dono)
    estado["pilares"][args.pilar] = {
        "status": args.status,
        "evidencia": "; ".join(evidencias) or None,
        "nota": args.nota,
        "atualizado_em": agora(),
    }
    if args.status == "nao-se-aplica":
        estado["pilares"][args.pilar]["confirmado_pelo_dono"] = args.confirmado_pelo_dono.strip()
    salvar(args.projeto, estado)
    r = resumo(estado)
    print(f"{NOMES[args.pilar]}: {args.status}  (cobertura {r['cobertura_pct']}%)")
    print(f"próxima ação: {proxima_acao(estado, r)}")


def cmd_pergunta(args):
    if args.pilar:
        pilar_valido(args.pilar)
    estado = carregar(args.projeto)
    avisar_dado_sensivel(args.texto)
    perguntas = estado.setdefault("perguntas", [])
    novo_id = max([q["id"] for q in perguntas], default=0) + 1
    perguntas.append({
        "id": novo_id,
        "pilar": args.pilar,
        "texto": args.texto,
        "status": "aberta",
        "resposta": None,
        "criada_em": agora(),
    })
    salvar(args.projeto, estado)
    print(f"pergunta {novo_id} registrada: {args.texto}")


def cmd_responder(args):
    avisar_dado_sensivel(args.resposta)
    estado = carregar(args.projeto)
    for q in estado.get("perguntas", []):
        if q["id"] == args.id:
            q["resposta"] = args.resposta
            q["status"] = "respondida"
            q["respondida_em"] = agora()
            salvar(args.projeto, estado)
            print(f"pergunta {args.id} respondida: {args.resposta}")
            return
    erro(f"pergunta {args.id} não existe")


def cmd_decisao(args):
    avisar_dado_sensivel(args.texto)
    estado = carregar(args.projeto)
    estado.setdefault("decisoes", []).append({"texto": args.texto, "quando": agora()})
    salvar(args.projeto, estado)
    print("decisão registrada")


def cmd_relatorio(args):
    estado = carregar(args.projeto)
    r = resumo(estado)
    if args.json:
        print(json.dumps({"estado": estado, "resumo": r,
                          "proxima_acao": proxima_acao(estado, r)}, ensure_ascii=False, indent=2))
        return
    print(f"# Proteções do projeto: {Path(estado['projeto']).name}")
    print()
    print(f"Objetivo: {estado.get('objetivo') or '(não definido)'}")
    print(f"Pronto quer dizer: {estado.get('criterio_de_pronto') or '(não definido)'}")
    grupos = [
        ("O que já está protegido", ("existe",)),
        ("O que está pela metade", ("parcial",)),
        ("O que falta", ("ausente",)),
        ("Ainda não olhei", ("desconhecido",)),
        ("Fica de fora neste projeto (não vou cobrar)", ("nao-se-aplica",)),
    ]
    for titulo, status in grupos:
        itens = [p for p in ORDEM if estado["pilares"].get(p, {}).get("status", "desconhecido") in status]
        if not itens:
            continue
        print()
        print(f"{titulo}:")
        for pilar in itens:
            d = estado["pilares"].get(pilar, {})
            linha = f"- {NOMES_SIMPLES[pilar]}"
            if d.get("nota"):
                linha += f": {d['nota']}"
            if d.get("evidencia"):
                linha += f" (onde conferi: {d['evidencia']})"
            if d.get("status") == "nao-se-aplica" and not d.get("confirmado_pelo_dono"):
                linha += " (ainda falta o seu sim)"
            print(linha)
    print()
    print(f"Resumo: {r['cobertos']} de {r['aplicaveis']} proteções prontas")
    abertas = [q for q in estado.get("perguntas", []) if q.get("status") == "aberta"]
    if abertas:
        print()
        print(f"Perguntas abertas ({len(abertas)}):")
        for q in abertas:
            print(f"- [{q['id']}] {q['texto']}")
    if estado.get("decisoes"):
        print()
        print(f"Decisões registradas ({len(estado['decisoes'])}):")
        for d in estado["decisoes"]:
            print(f"- {d['texto']}")
    print()
    print(f"Próxima ação: {proxima_acao(estado, r)}")


def cmd_listar(args):
    for pilar, nome in PILARES:
        print(f"{pilar:16} {nome}")


def main():
    for saida in (sys.stdout, sys.stderr):
        # Terminal do Windows pode não ser UTF-8 por padrão.
        saida.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Checklist de governança de um projeto.")
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("init", help="criar o estado do projeto")
    p.add_argument("projeto")
    p.add_argument("--objetivo", required=True)
    p.add_argument("--pronto", required=True, help="critério de pronto definido pela pessoa")
    p.add_argument("--forcar", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("marcar", help="registrar o diagnóstico de um pilar")
    p.add_argument("projeto")
    p.add_argument("pilar")
    p.add_argument("status")
    p.add_argument("--evidencia", action="append",
                   help="arquivo:linha relativo ao projeto, ex: schemas/x.json:1 (pode repetir)")
    p.add_argument("--nota", help="o que falta, ou o motivo de não se aplicar")
    p.add_argument("--confirmado-pelo-dono",
                   help="obrigatório em nao-se-aplica: o que o dono respondeu ao concordar")
    p.set_defaults(func=cmd_marcar)

    p = sub.add_parser("pergunta", help="registrar pergunta pendente à pessoa")
    p.add_argument("projeto")
    p.add_argument("--texto", required=True)
    p.add_argument("--pilar")
    p.set_defaults(func=cmd_pergunta)

    p = sub.add_parser("responder", help="registrar a resposta da pessoa")
    p.add_argument("projeto")
    p.add_argument("id", type=int)
    p.add_argument("--resposta", required=True)
    p.set_defaults(func=cmd_responder)

    p = sub.add_parser("decisao", help="registrar decisão da pessoa, inclusive pulo de etapa")
    p.add_argument("projeto")
    p.add_argument("--texto", required=True)
    p.set_defaults(func=cmd_decisao)

    p = sub.add_parser("relatorio", help="mostrar estado, cobertura e próxima ação")
    p.add_argument("projeto")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_relatorio)

    p = sub.add_parser("listar", help="listar pilares e seus identificadores")
    p.set_defaults(func=cmd_listar)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
