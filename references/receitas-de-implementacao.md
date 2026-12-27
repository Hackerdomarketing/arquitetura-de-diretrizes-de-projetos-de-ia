# Receitas de implementação

Receitas concretas para a Etapa 4. Escolher pelo tipo de alvo, não pelo pilar: o que muda entre alvos é onde cada pilar mora.

## Onde cada pilar mora, por tipo de alvo

| Pilar | Skill de agente | Projeto de software | Pipeline de dados | Gerador de documento |
|-------|----------------|--------------------|-------------------|----------------------|
| Contrato | Seção de saída e formato do artefato | Schema, tipos, API | Schema da tabela e do payload | Template com campos obrigatórios |
| Caminho único | Um comando documentado | `make conferir-e-entregar`, `npm run conferir-e-entregar` (ou o comando que já existe) | Um job que roda a cadeia | Um script que gera e confere |
| Portões | Comandos de validação em ordem | Lint, testes, build, smoke | Contrato, carga, qualidade | Estrutura, conteúdo, render |
| Ambiente real | Navegador, CLI ou arquivo real | Teste de integração no ambiente | Carga em banco real | Abrir o arquivo gerado |
| Recibo | Arquivo de resumo do comando | Relatório de build | Manifesto de execução | Recibo de geração |
| Limite de reparo | No contrato de entrega | No guia de contribuição | No runbook | No contrato de geração |
| Regra de resposta | Seção de saída da skill | No README e no AGENTS.md | No runbook | No contrato de geração |

## Antes de instalar: sistema e lugar

1. Descobrir o sistema operacional e testar qual comando de Python responde (`python3` no Mac/Linux; `py -3` ou `python` no Windows).
2. Ver se o projeto já tem um comando que confere e entrega (alvo do `make`, script do `npm`): se tem, usar ele. Só se não existir, escrever `conferir_e_entregar.py` em `ferramentas-de-verificacao/`. Conferidores novos são em Python, na mesma pasta, com `pathlib`, sem `/` montado à mão.
3. Gatilho em `settings.json` usa o comando encontrado no passo 1. Se for preciso instalador, entregar em Python ou com os passos em PowerShell, nunca só em bash.
4. No `CLAUDE.md`/`AGENTS.md`, acrescentar só o bloco `<!-- DIRETRIZES: início -->` … `<!-- DIRETRIZES: fim -->`; nunca sobrescrever.

## Esqueleto de um portão

```python
def portao(resultado, contrato) -> list:
    """Devolve lista de problemas. Vazia = passou."""
    problemas = []
    if not contrato.valido(resultado):
        problemas.append({
            "codigo": "contrato/invalido",
            "caminho": contrato.caminho_do_erro(resultado),
            "evidencia": contrato.detalhe(resultado),
            "correcao": contrato.correcao_sugerida(resultado),
        })
    return problemas
```

Regras do esqueleto:

- Um portão devolve problemas, não imprime e não decide sozinho o que fazer.
- Cada problema tem código, caminho, evidência e correção sugerida — é isso que permite ao agente consertar sem ler o código.
- Quem chama decide: parar na primeira falha, acumular ou continuar.

## Cadeia de portões

```python
def conferir_e_entregar(entrada, saida, arquivo_do_recibo):
    problemas = []
    for nome, portao in [("contrato", p_contrato), ("publicacao", p_publica),
                         ("artefato", p_artefato), ("ambiente", p_ambiente)]:
        problemas = portao(entrada, saida)
        if problemas:
            return {"ok": False, "portao": nome, "problemas": problemas}
    return {"ok": True, "recibo": escrever_recibo(entrada, saida, arquivo_do_recibo)}
```

- Parar no primeiro portão que falha.
- Cada rodada de revisão grava seu próprio arquivo (`<item>-recibo-rodada-2-AAAA-MM-DD.md`), porque a evidência pertence aos bytes.
- Saída diferente de zero quando `ok` é falso.

## Portão das etapas numeradas

Quando o contrato tem uma tabela de etapas (`<item>-1-...`, `<item>-2-...`), um portão confere que todas existem e não estão vazias. A lista vem da tabela do contrato, não da memória do agente.

```python
def etapas_completas(pasta_do_item, etapas):
    """etapas = {1: "texto-original", 2: "desconstrucao"}, lidas da tabela do contrato."""
    problemas = []
    for numero, nome in etapas.items():
        achados = sorted(pasta_do_item.glob(f"*-{numero}-{nome}-*.md"))
        if not achados or not achados[-1].read_text(encoding="utf-8").strip():
            problemas.append({
                "codigo": "etapa/ausente-ou-vazia",
                "caminho": pasta_do_item.name,
                "evidencia": f"etapa {numero} ({nome})",
                "correcao": "produzir a etapa antes de entregar",
            })
    return problemas
```

## Recibo mínimo

```json
{
  "ok": true,
  "rodada": 1,
  "portoes": {"contrato": "pass", "publicacao": "pass", "artefato": "pass", "ambiente": "pass"},
  "insumo": {"caminho": "pedido.json", "sha256": "..."},
  "resultado": {"caminho": "saida.html", "sha256": "..."},
  "etapas": [
    {"etapa": 1, "caminho": "item-1-texto-original-2026-01-01.md", "sha256": "..."},
    {"etapa": 2, "caminho": "item-2-desconstrucao-2026-01-01.md", "sha256": "..."}
  ],
  "medicoes": {"tempo_ms": 1840, "largura_px": 1200},
  "revisao_visual": "nao-solicitada"
}
```

Três regras:

- Hash do insumo e do resultado: sem eles o recibo não prova nada. Com etapas numeradas, um hash por etapa na lista `etapas`.
- O nome do arquivo sempre leva `recibo`, nunca "comprovante".
- `revisao_visual` é um campo separado, e "nao-solicitada" nunca é "aprovada".
- O recibo completo fica em arquivo; a resposta ao usuário mostra só o resumo.
- O recibo não cita caminho da pasta confidencial (`_arquivos-confidenciais-fora-do-github/`, `_confidencial-cliente/`) nem traz senha ou dado pessoal.
- Sem `rodada` ou hash no texto, o `auditar.py` trata o arquivo como sinal fraco.

## Contrato mínimo

```json
{
  "schema_version": 1,
  "type": "object",
  "additionalProperties": false,
  "required": ["titulo", "itens"],
  "properties": {
    "titulo": {"type": "string", "minLength": 1},
    "itens": {"type": "array", "minItems": 1}
  }
}
```

- `additionalProperties: false` é o que impede o agente de inventar campo.
- `schema_version` é o que permite evoluir sem quebrar o material antigo.
- Validar com o validador do próprio projeto, não com um script novo.

## Limite de reparo, como texto

Copiar para o contrato de entrega do alvo, ajustando os números:

> Depois de editar, rodar o comando completo de novo. Contar o limite por problema, usando código, sujeito e evidência: um problema novo abre sua própria contagem. No máximo 2 tentativas iguais por problema; depois, mudar de rota (inspecionar a medição ou o contrato e tentar um caminho materialmente diferente). Cada rota materialmente diferente conta como uma das 7 rotas; só parar e relatar a lacuna concreta depois de 7 rotas, ou antes apenas em bloqueio humano (senha, código, CAPTCHA, risco de dano).

## Quando o alvo é uma skill: como impedir que o agente pule etapas

Este é o caso mais comum e o mais difícil, porque quem executa a skill é um agente que decide o que usar. Cinco mecanismos, em ordem de força:

1. **Um bloco de inegociáveis no topo do SKILL.md**, com no máximo sete itens, em imperativo. É o que o agente lê primeiro e o que ele consulta quando quer pular algo. Se o bloco tiver vinte itens, ele vira ruído e o agente escolhe os três que quer.
2. **Um comando único que roda a cadeia inteira.** O agente não escolhe o que rodar se existe um comando que roda tudo. Documentar "rode estes cinco comandos" é convite para pular quatro.
3. **Um portão que falha se uma etapa foi pulada.** O recibo exige o resultado de cada portão; etapa ausente vira erro, não aviso.
4. **Uma regra de resposta que exige mostrar o estado.** Exigir no início de cada resposta de trabalho um resumo curto, em linguagem simples ("o que já está feito / o que falta"), obriga o agente a confrontar o que pulou — e a pessoa a ver.
5. **A prova de fogo.** Rodar um agente novato, sem contexto, e observar se ele pula. É o único teste que mede o problema de verdade: os quatro mecanismos anteriores só provam que a instrução existe, não que ela é seguida.

Sinais de que a skill está falhando neste ponto: o agente roda só o que já conhece; ele afirma que verificou sem ter rodado; ele escolhe um atalho "equivalente" sem dizer; a resposta final não menciona o que ficou de fora.

## Quando o alvo já está em produção

Não reescrever a cadeia do zero. Ordem de menor risco:

1. Medir o estado atual: rodar a cadeia que existe e guardar o recibo como linha de base.
2. Adicionar o contrato do resultado como validação opcional, sem bloquear.
3. Tornar a validação bloqueante quando ela parar de dar falso positivo.
4. Adicionar o portão do ambiente real em uma fatia pequena do fluxo.
5. Só depois, publicação transacional e congelamento de entradas.

Cada passo é reversível e tem recibo próprio.
