---
name: arquitetura-de-diretrizes-de-projetos-de-ia
description: "Transforma o que o agente está construindo — projeto, skill, pipeline, gerador de documentos — em uma fábrica com controle de qualidade certificado: lê o projeto inteiro, diagnostica o que falta, entrevista a pessoa pedindo materiais e implementa contrato do resultado, caminho único de entrega, portões em cadeia, verificação no ambiente real, recibo preso aos bytes e limite de reparo. Usar quando: (1) o usuário quer que o que está criando erre menos e acerte mais; (2) uma skill ou projeto falha porque o agente pula etapas ou usa só o que quer; (3) o usuário pede governança, controle de qualidade, cadeia de custódia, portões, recibo, evidência ou auditoria para algo em construção; (4) antes de entregar um sistema que outros agentes vão operar. Não usar para auditoria de segurança nem revisão de código pontual."
license: MIT
metadata:
  author: Rafa Marks
  created: "2026-12-21"
---

# Arquitetura de Diretrizes de Projetos de IA

## O que esta skill faz

Transforma qualquer sistema que produz um resultado — projeto, skill, pipeline, gerador de relatório — em uma **fábrica com controle de qualidade certificado**: contrato do resultado, um único caminho de entrega, portões que param no primeiro erro, um portão no ambiente real, recibo preso aos bytes e limite de reparo.

**Ordem com as outras skills:** Criador de Projetos (monta ou adota a pasta) → Nomenclatura (decide os nomes dentro do mapa do Criador; em pasta e código existentes só sugere renomear) → Arquitetura de Diretrizes (instala as travas em cima do que existe).

A tese é uma só: agentes erram menos quando "está pronto" deixa de ser opinião e vira medição. Erram muito menos quando existe um mínimo que eles não podem pular.

O método vem da engenharia reversa da skill Archify 3.2.0, o exemplo mais madro de governança de artefato que existe hoje em forma de skill.

## As sete inegociáveis

O sistema alvo só é considerado governado quando estas sete existem — ou quando a pessoa decide que uma não se aplica, e isso fica escrito no estado.

| # | Pilar | Pergunta que responde | Sinal de que existe |
|---|-------|----------------------|---------------------|
| 1 | Contrato do resultado | O que é um resultado válido? | Um formato declarativo que a máquina valida |
| 2 | Caminho único de entrega | Como se entrega? | Um comando que roda tudo; nada feito na mão |
| 3 | Portões em cadeia | O que é verificado, em que ordem? | Estático, publicação, artefato, ambiente; para no primeiro erro |
| 4 | Portão no ambiente real | Funciona onde vai ser usado? | Medição no ambiente de verdade, não num substituto |
| 5 | Recibo preso aos bytes | O que foi provado, sobre o quê? | Recibo com hash do insumo e do resultado |
| 6 | Limite de reparo | Quando parar de consertar? | N reparos, inspecionar contrato, reportar a lacuna |
| 7 | Regra de resposta | O que o agente pode afirmar? | Verificado e aprovado nunca são a mesma palavra |

O critério objetivo de "existe" de cada pilar está em `references/catalogo-de-pilares.md`. Ler antes de diagnosticar.

## As quebras

Estas seis regras não são negociáveis para quem usa esta skill. São o mínimo que impede o agente de fazer só o que quer.

1. **Toda afirmação sobre o projeto tem caminho e linha.** Sem citação, não foi lido. Escrever `renderers/shared/geometry.mjs:120`, nunca "o código de geometria".
2. **A pessoa decide o que é "pronto".** Perguntar na Etapa 0 e registrar. Nunca decidir sozinho que já está bom o suficiente.
3. **Pergunta antes de escrever.** Antes de implementar, dizer o que vai mudar e pedir o material que falta. Se a pessoa não tiver, ajudar a criar um rascunho — e rotulá-lo como rascunho até ela confirmar.
4. **O checklist é a ordem.** Etapa pulada é etapa declarada no recibo, com o motivo.
5. **Nada é entregue sem rodar a verificação**, e a resposta distingue o que a máquina mediu do que um olho aprovou.
6. **Nunca inventar material da pessoa:** datas, valores, regras de negócio, nomes, credenciais. Se falta, perguntar.

## Fluxo

### Antes de tudo — descobrir o sistema e usar o caminho completo

Os scripts desta skill são chamados pelo **caminho completo**, porque o comando roda de dentro do projeto da pessoa, onde a pasta `scripts/` não existe. Descobrir o sistema operacional no começo e usar o comando de Python que existe nele:

| Sistema | Comando do Python | Caminho do script |
|---------|-------------------|-------------------|
| Mac e Linux | `python3` | `~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/estado.py` |
| Windows | `py -3` (se não existir, `python`) | `"%USERPROFILE%\.claude\skills\arquitetura-de-diretrizes-de-projetos-de-ia\scripts\estado.py"` |

No PowerShell, `%USERPROFILE%` é escrito `$env:USERPROFILE`. Nos exemplos abaixo aparece a forma Mac/Linux.

Tudo que esta skill instala no projeto segue a mesma regra:

- conferir qual comando de Python existe antes de escrever qualquer comando, gatilho (hook) ou configuração; o `settings.json` usa exatamente o comando que existe naquele computador;
- o comando único e os conferidores são scripts Python (rodam nos três sistemas), com caminhos via `pathlib`; instalador só em bash não basta — oferecer também o instalador em Python ou os passos em PowerShell;
- pasta nova para instalar ou guardar coisa fica dentro de `Documentos` (`~/Documents/...`).

### Etapa 0 — Enquadrar

**Ler o `CONTEXT.md` primeiro, se existir.** Ele é o mestre das decisões. Quando o Criador de Projetos já entrevistou a pessoa, reaproveitar as respostas e perguntar só o que falta: é uma entrevista só.

Fora isso, antes de ler o resto do projeto, perguntar o mínimo em um lote de no máximo 4 (o que sobrar vai no lote seguinte):

- O que exatamente está sendo construído, e o que ele produz?
- Quem consome o resultado: uma pessoa, outro agente, um sistema?
- O que já existe hoje, e o que já foi tentado?
- O que é "pronto" para você? Se a pessoa não souber, propor três critérios e pedir que escolha.
- O que mais irrita quando isso falha?

Registrar objetivo e critério de pronto:

```bash
python3 ~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/estado.py init <projeto> --objetivo "..." --pronto "..."
```

Sem critério de pronto não há diagnóstico, só opinião.

A decisão mora no `CONTEXT.md`; o estado (`.governanca/estado.json`) e o `BACKLOG` apontam para ela em vez de repetir (ex.: `--pronto "ver CONTEXT.md, decisões travadas"`). O `.governanca/` fica fora do GitHub (o script acrescenta ao `.gitignore`). Nunca gravar senha, documento ou dado pessoal nas respostas.

### Etapa 1 — Ler o projeto inteiro

Ler de verdade: estrutura, entrypoints, contratos, testes, CI, scripts, documentação e as promessas feitas nos docs.

- Rodar `python3 ~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/auditar.py <projeto>` para um inventário rápido de candidatos por pilar. O inventário é candidato, não veredito: confirmar lendo.
- Se o projeto for grande, rodar 2 a 4 subagentes em paralelo, cada um com escopo disjunto e uma pergunta específica. Exemplos: "quais comandos existem e o que cada um verifica?", "quais contratos existem e quem os valida?", "o que é verificado no ambiente real?", "o que os docs prometem e o que o código faz?". Cada um devolve caminhos e linhas, não resumo.
- **CRITICAL:** ler só o README e concluir é a falha mais comum desta etapa.

### Etapa 2 — Diagnosticar

Para cada pilar, marcar `existe`, `parcial`, `ausente` ou `nao-se-aplica`, com evidência e uma frase do que falta:

```bash
python3 ~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/estado.py marcar <projeto> contrato parcial \
  --evidencia "schemas/pedido.schema.json:1" \
  --nota "valida só o formato; ninguém roda"
```

A evidência é `arquivo:linha` relativo ao projeto. O script recusa arquivo que não existe, arquivo vazio, linha além do fim e arquivo de pasta confidencial.

Marcar `nao-se-aplica` só depois do "sim" do dono, registrado em `--confirmado-pelo-dono "..."` (um mesmo "sim" pode valer para vários pilares perguntados juntos).

Registrar também o que já está bom. Governança não é só o que falta: é o que não se pode quebrar.

Quando o alvo for uma skill e o problema for o agente pular etapas, ler a seção "Quando o alvo é uma skill" de `references/receitas-de-implementacao.md` antes de responder: ela traz os cinco mecanismos que forçam o mínimo.

### Etapa 3 — Priorizar com a pessoa

Mostrar o relatório, listar **todas** as lacunas em linguagem simples e propor corrigir todas.

```bash
python3 ~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/estado.py relatorio <projeto>
```

Executar em sequência, nesta ordem: contrato, caminho único, portões, ambiente real, recibo, limite de reparo, regra de resposta. Sem contrato, portão não tem o que medir. A ordem define o que vem primeiro, não o que fica de fora: nenhuma lacuna fica para depois sem autorização explícita da pessoa. O que está marcado `nao-se-aplica` com o "sim" do dono não é lacuna e não se cobra de novo. Em cada uma, começar pela menor versão que já mede algo.

### Etapa 4 — Trabalhar lacuna a lacuna

Para cada lacuna, um ciclo curto:

1. **Perguntar** o que a pessoa já tem: regra, exemplo bom, exemplo ruim, material de referência.
2. **Pedir o material** dizendo para que serve. Se ela não tiver, ajudar a criar: propor um rascunho curto e pedir confirmação. Rascunho não vira regra sozinho.
3. **Implementar a menor versão que já mede algo.** Um portão que mede uma coisa vale mais que um contrato bonito que ninguém roda.
4. **Verificar rodando de verdade** e mostrar o resultado.
5. **Marcar no estado** e perguntar a próxima coisa.

O roteiro de perguntas e a lista de materiais estão em `references/roteiro-de-entrevista.md`. As receitas por tipo de alvo estão em `references/receitas-de-implementacao.md`.

Para não perguntar duas vezes:

```bash
python3 ~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/estado.py pergunta <projeto> --pilar recibo --texto "Você tem um recibo que considera bom?"
python3 ~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/estado.py responder <projeto> 1 --resposta "Não, nunca tive"
```

### Etapa 5 — Prova de fogo

Rodar um subagente sem contexto, com apenas as instruções do sistema alvo, e pedir uma tarefa realista. Observar três coisas:

- ele pula alguma etapa?
- ele inventa o que não sabe?
- ele afirma o que não verificou?

Cada falha observada vira uma regra escrita ou um portão. Repetir até o novato errar menos. Esta é a única prova empírica de que a governança funciona.

### Etapa 6 — Entregar

Fechar com um recibo que responde: o que foi implementado, o que foi medido e com qual evidência, o que continua aberto e o que a pessoa precisa decidir. Nunca "está tudo pronto".

## Ao instalar num projeto que já existe

**Quem escreve o `CLAUDE.md`:** o Criador cria; esta skill só acrescenta um bloco próprio, e nunca sobrescreve o arquivo (vale também para o `AGENTS.md`). Se o bloco já existe, atualizar só o que está dentro dele.

```markdown
<!-- DIRETRIZES: início -->
...regras de conferir e entregar deste projeto...
<!-- DIRETRIZES: fim -->
```

**Nomes reservados** (já previstos no mapa do `CONTEXT.md` como "pastas que podem surgir", gatilho "quando instalar as diretrizes"; se o mapa não os tiver, acrescentar):

- `contrato-do-resultado.md`, na raiz — o contrato;
- `ferramentas-de-verificacao/` — o comando único de conferir e entregar e os conferidores (permitida mesmo em projeto que não é de programação);
- `.governanca/` — estado das diretrizes, fora do GitHub.

**Recibos:** o nome do arquivo sempre leva a palavra `recibo`, nunca "comprovante" (o inventário trata "comprovante" como papelada financeira e o ignora). Sem pasta por rodada. Um arquivo por rodada, com o número no nome, junto do item (`<item>-recibo-rodada-2-AAAA-MM-DD.md`); com muitos itens (ex.: conteúdo diário), um registro por mês (`recibos-AAAA-MM.md`). Recibo nunca cita caminho de pasta confidencial.

**Cliente recorrente:** `.governanca/`, `ferramentas-de-verificacao/` e `contrato-do-resultado.md` ficam na raiz do cliente; cada campanha é um item, com o recibo junto dela.

**Auditoria da copy:** quando o projeto tem checklist de auditoria contra a oferta do `CONTEXT.md` (preço, garantia, promessa, bônus, prazo, promessas proibidas), esse checklist **é** o portão: não criar um segundo. Resultado em `auditoria-da-copy-<peca>-<produto>-rodada-N-AAAA-MM-DD.md`, com passou/não passou por item. O conferidor calcula o hash [a "impressão digital" do arquivo] da peça; tamanho mínimo e seções obrigatórias fazem parte desse mesmo portão, não de um segundo.

**Fábrica com caixa de entrada** (itens chegam e são processados):

- o conferidor emite o recibo e SÓ ENTÃO move o arquivo para fora da caixa de entrada; até lá o arquivo fica nela, com a situação no nome;
- `prompts-originais/` fica intocado; a regra que vira contrato vai para `contrato-do-resultado.md`, na raiz;
- com dois arquivos da mesma etapa, vale o da rodada registrada no recibo;
- arquivo vazio não passa: o portão confere tamanho mínimo e seções obrigatórias.

**Quando aplicar o mínimo:** várias peças da mesma campanha (vários anúncios, vários e-mails) contam como repetição, mesmo que a campanha aconteça uma vez só. Nesse caso, aplicar só o mínimo.

**"Só o mínimo"** quer dizer: contrato curto, um portão e o recibo. O resto é marcado `nao-se-aplica` com o "sim" do dono, e o relatório para de cobrar.

**Nomes no código que já existe:** não sugerir trocar, a não ser que o dono peça.

## O que é livre

Depois do mínimo, o resto é decisão de projeto. O catálogo em `references/catalogo-de-pilares.md` lista doze opcionais: publicação transacional, congelamento de entradas, regras como fórmulas, diagnóstico acionável, isolamento em processos filhos, caminho hostil, triagem, exemplos de referência, zero dependências, internacionalização, migrações e versionamento.

Regra: só implementar um opcional quando ele resolver uma falha observada. Governança sem falha observada é burocracia.

## Regras de resposta

- A pessoa pode não ser técnica. Falar em linguagem simples; termo técnico inevitável vai explicado entre colchetes com exemplo do dia a dia (ex.: hash [a "impressão digital" do arquivo: se uma letra muda, ela muda]).
- Abrir cada resposta de trabalho com um resumo curto em três grupos: **O que já está protegido**, **O que falta** e **O que vou fazer agora**. Sem tabela técnica de pilares e sem os nomes internos deles.
- Uma pergunta por vez quando a decisão muda o rumo; até quatro em lote quando são independentes.
- Nunca chamar de "verificado" o que só passou em teste automático. Escrever "verificado automaticamente; não revisado por olho humano".
- Não recitar comandos, hashes ou rodadas de reparo: eles ficam no recibo.
- Se a pessoa pedir para pular uma etapa, registrar a decisão em uma linha e seguir. As quebras 1, 2, 5 e 6 continuam valendo: evidência, critério de pronto, verificação e nada inventado não se negociam, nem sob pressa.

## Referências

| Arquivo | Quando ler |
|---------|-----------|
| `references/catalogo-de-pilares.md` | antes de diagnosticar (Etapa 2) e antes de implementar (Etapa 4) |
| `references/roteiro-de-entrevista.md` | Etapas 0 e 4: o que perguntar, o que pedir, como ajudar a criar |
| `references/receitas-de-implementacao.md` | Etapa 4: como implementar cada pilar em cada tipo de alvo |
| `~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/estado.py` | sempre: é o checklist que sobrevive entre turnos |
| `~/.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia/scripts/auditar.py` | Etapa 1: inventário rápido de candidatos |
