# Arquitetura de Diretrizes de Projetos de IA

<a name="english"></a>

![Arquitetura de Diretrizes de Projetos de IA: "Done" becomes something you can measure.](docs/capa-en.jpg)

[![MIT license](https://img.shields.io/badge/license-MIT-black)](LICENSE)
[![Claude Code skill](https://img.shields.io/badge/Claude_Code-skill-red)](https://code.claude.com/docs/en/skills)
[![Installer for Mac, Windows and Linux](https://img.shields.io/badge/Mac%20%7C%20Windows%20%7C%20Linux-installer-black)](instalar.py)
[![README in English and Portuguese](https://img.shields.io/badge/README-EN%20%7C%20PT--BR-grey)](#pt-br)

[Leia em português (Brasil)](#pt-br)

**A Claude Code skill that installs quality gates in your project, so that "done" means checked, with a receipt.**

The AI says the work is ready. You open it and a step was skipped, a number is wrong, or nobody ever looked at the result where it is going to be used. Asking it to "be careful" changes nothing, because nothing stops the delivery.

This skill reads your project first, asks you what "done" means, and then closes the gaps one by one: a written contract for the result, a single delivery path, checks that stop at the first error, a test in the real environment, a receipt tied to the exact files, a limit on repair attempts and an honest way of answering. It works for anything that produces a result: reports, sales pages, videos, spreadsheets or software. The skill holds its conversation in Portuguese.

## What makes it different

![Before: a smiling robot walks around the inspection gate carrying a broken box stamped DONE, under the word "DONE". After: the owner calmly reads a receipt next to a sealed box that went through three gates. DONE, WITH PROOF. 5 of 5 fake proofs refused in tests.](docs/comparacao-en.jpg)

| | Just asking the AI | With this skill |
|---|---|---|
| Reads the project citing file and line | ❌ | ✅ |
| Asks you what "done" means before writing | ❌ | ✅ |
| Keeps the diagnosis between turns | ❌ | ✅ |
| Refuses evidence that does not exist | ❌ | ✅ |
| Refuses "does not apply" without your yes | ❌ | ✅ |
| Separates "checked" from "approved by you" | ❌ | ✅ |

The first column describes a plain request with no method installed. It is an illustration of the process, not a benchmark.

In a test on a demo project we tried to mark a protection as existing with five false proofs: a file that does not exist, a line past the end, an empty file, a file inside a confidential folder and a file outside the project. The skill's state script refused all five.

## See it working

![Flow: you ask; it reads the project citing file and line; you define what done means; it closes every gap and proves it with a receipt.](docs/fluxo-en.jpg)

Example request:

```text
My sales report keeps coming out wrong. I want guardrails in this project.
```

After reading and asking, the first report looks like this:

![Report of a demo project: one protection half in place with README.md line 3 as evidence, six missing, 0 of 7 ready. Real script output, translated from Portuguese and shortened.](docs/resultado-en.jpg)

## Install

You need [Claude Code](https://code.claude.com/docs/en/overview), Git and Python 3.

Mac or Linux:

```bash
git clone https://github.com/Hackerdomarketing/arquitetura-de-diretrizes-de-projetos-de-ia.git "$HOME/Documents/instaladores-de-skills/arquitetura-de-diretrizes"
python3 "$HOME/Documents/instaladores-de-skills/arquitetura-de-diretrizes/instalar.py"
```

Windows (PowerShell):

```powershell
git clone https://github.com/Hackerdomarketing/arquitetura-de-diretrizes-de-projetos-de-ia.git "$HOME/Documents/instaladores-de-skills/arquitetura-de-diretrizes"
py -3 "$HOME/Documents/instaladores-de-skills/arquitetura-de-diretrizes/instalar.py"
```

Success looks like a line starting with `PRONTO.` ("ready") followed by the folder `.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia`. If a previous copy exists, it is moved to `Documents/backups-de-skills` first.

<details>
<summary>Or let Claude Code install it for you</summary>

Paste this into Claude Code:

```text
Install the skill from https://github.com/Hackerdomarketing/arquitetura-de-diretrizes-de-projetos-de-ia : clone it into Documents/instaladores-de-skills and run its instalar.py
```

</details>

## First use

Open a new Claude Code conversation inside your project.

| You say | What happens |
|---|---|
| "I want guardrails in this project" | It reads the project, asks up to four questions and starts the diagnosis. |
| "The agent keeps skipping steps" | It looks for where a step can be skipped and proposes something that blocks it, instead of a promise. |
| "I'm in a hurry, do it now" | It still asks what counts as done before writing. |

Expected first output: a few short questions about the result you want, then the report of what is protected and what is missing.

## What every project gets

- A diagnosis of the seven protections, each with file and line as evidence.
- `contrato-do-resultado.md`, the written rule of what a correct result is.
- `ferramentas-de-verificacao/`, the checks written by the agent for your case. The skill brings the method, not ready-made checks.
- A short marked block added to your `CLAUDE.md` or `AGENTS.md`, without overwriting what is there.
- `.governanca/`, the saved state, added to `.gitignore` so it does not go to GitHub.

## What is in this repository

| Item | What it is for |
|---|---|
| `SKILL.md` | The method the agent follows. |
| `references/` | Interview guide, catalog of protections and implementation recipes. |
| `scripts/auditar.py` | Lists candidate files for each protection. A candidate is not a verdict. |
| `scripts/estado.py` | Records the diagnosis and refuses invalid evidence. |
| `evals/` | Example requests used to test the skill. |
| `instalar.py`, `instalar.sh` | Installer. |

## Works well with

The three skills are used in this order:

1. [Criador de Projetos](https://github.com/Hackerdomarketing/criador-de-projetos-no-claude-code) creates the folders.
2. [Nomenclatura](https://github.com/Hackerdomarketing/mestre-em-nomeclatura-e-organizacao-de-pastas-e-arquivos) names what goes inside them.
3. Arquitetura de Diretrizes de Projetos de IA installs the checks on top, reusing the `CONTEXT.md` left by the first one.

Each one also works alone.

## Limits

- It is not a security audit or a one-off code review.
- The scripts check that the cited evidence exists. Whether it is enough is still judgment, yours and the agent's.
- The installer was tested on macOS.

## Author and license

By Rafa Marks. [MIT License](LICENSE).

The method was studied from [Archify](https://github.com/tt-a1i/archify) 3.2.0, by tt-a1i (Apache-2.0).

---

<a name="pt-br"></a>

# Arquitetura de Diretrizes de Projetos de IA

![Arquitetura de Diretrizes de Projetos de IA: "Pronto" vira coisa que dá para medir.](docs/capa-pt.jpg)

[![Licença MIT](https://img.shields.io/badge/license-MIT-black)](LICENSE)
[![Skill do Claude Code](https://img.shields.io/badge/Claude_Code-skill-red)](https://code.claude.com/docs/en/skills)
[![Instalador para Mac, Windows e Linux](https://img.shields.io/badge/Mac%20%7C%20Windows%20%7C%20Linux-installer-black)](instalar.py)
[![README em inglês e português](https://img.shields.io/badge/README-EN%20%7C%20PT--BR-grey)](#english)

[Read in English](#english)

**Uma skill do Claude Code que instala travas de qualidade no seu projeto, para "pronto" querer dizer conferido, com recibo.**

A IA diz que o trabalho está pronto. Você abre e uma etapa foi pulada, um número está errado ou ninguém olhou o resultado no lugar onde ele vai ser usado. Pedir para "ter cuidado" não muda nada, porque nada impede a entrega.

Esta skill lê o seu projeto primeiro, pergunta o que "pronto" quer dizer e depois fecha as falhas uma por uma: a regra escrita do resultado, um único caminho de entrega, conferências que param no primeiro erro, um teste no lugar real de uso, um recibo preso aos arquivos exatos, um limite de tentativas de conserto e um jeito honesto de responder. Serve para qualquer coisa que produza um resultado: relatório, página de vendas, vídeo, planilha ou programa. Ela conversa em português.

## O que ela faz de diferente

![Antes: um robô sorridente dá a volta no portal de inspeção carregando uma caixa quebrada carimbada PRONTO, sob a palavra "PRONTO". Depois: o dono lê tranquilo um recibo ao lado de uma caixa lacrada que passou por três portais. PRONTO, COM PROVA. 5 de 5 provas falsas recusadas em teste.](docs/comparacao-pt.jpg)

| | Só pedir para a IA | Com esta skill |
|---|---|---|
| Lê o projeto citando arquivo e linha | ❌ | ✅ |
| Pergunta o que é "pronto" antes de escrever | ❌ | ✅ |
| Guarda o diagnóstico entre uma conversa e outra | ❌ | ✅ |
| Recusa prova que não existe | ❌ | ✅ |
| Recusa "não se aplica" sem o seu sim | ❌ | ✅ |
| Separa "conferido" de "aprovado por você" | ❌ | ✅ |

A primeira coluna descreve um pedido simples, sem método instalado. É uma ilustração do processo, não uma medição.

Num teste em um projeto de demonstração, tentamos marcar uma proteção como existente com cinco provas falsas: um arquivo que não existe, uma linha depois do fim, um arquivo vazio, um arquivo de pasta confidencial e um arquivo fora do projeto. O script de estado da skill recusou as cinco.

## Veja funcionando

![Fluxo: você pede; ela lê o projeto citando arquivo e linha; você define o que é pronto; ela fecha cada falha e prova com um recibo.](docs/fluxo-pt.jpg)

Pedido de exemplo:

```text
Meu relatório de vendas sai errado. Quero uma trava neste projeto.
```

Depois de ler e perguntar, o primeiro relatório fica assim:

![Relatório de um projeto de demonstração: uma proteção pela metade com README.md linha 3 como prova, seis faltando, 0 de 7 prontas. Saída real do script, encurtada e acentuada.](docs/resultado-pt.jpg)

## Instalação

Você precisa do [Claude Code](https://code.claude.com/docs/en/overview) [o programa em que se conversa com o Claude e ele mexe nos arquivos], do Git [o programa que baixa a pasta do GitHub] e do Python 3 [o que roda o instalador].

O jeito mais fácil é copiar a frase abaixo e colar no Claude Code. Ele instala para você.

```text
Instale a skill de https://github.com/Hackerdomarketing/arquitetura-de-diretrizes-de-projetos-de-ia : baixe em Documents/instaladores-de-skills e rode o instalar.py
```

<details>
<summary>Prefere instalar à mão?</summary>

Mac ou Linux:

```bash
git clone https://github.com/Hackerdomarketing/arquitetura-de-diretrizes-de-projetos-de-ia.git "$HOME/Documents/instaladores-de-skills/arquitetura-de-diretrizes"
python3 "$HOME/Documents/instaladores-de-skills/arquitetura-de-diretrizes/instalar.py"
```

Windows (PowerShell):

```powershell
git clone https://github.com/Hackerdomarketing/arquitetura-de-diretrizes-de-projetos-de-ia.git "$HOME/Documents/instaladores-de-skills/arquitetura-de-diretrizes"
py -3 "$HOME/Documents/instaladores-de-skills/arquitetura-de-diretrizes/instalar.py"
```

</details>

Deu certo quando aparece uma linha começando com `PRONTO.` seguida da pasta `.claude/skills/arquitetura-de-diretrizes-de-projetos-de-ia`. Se já existir uma versão anterior, ela é guardada antes em `Documents/backups-de-skills`.

## Primeiro uso

Abra uma conversa nova do Claude Code dentro da pasta do seu projeto.

| Você diz | O que acontece |
|---|---|
| "Quero travas neste projeto" | Ela lê o projeto, faz até quatro perguntas e começa o diagnóstico. |
| "O agente fica pulando etapas" | Procura onde a etapa pode ser pulada e propõe algo que impede, no lugar de uma promessa. |
| "Estou com pressa, faz logo" | Ela ainda pergunta o que conta como pronto antes de escrever. |

O que esperar primeiro: algumas perguntas curtas sobre o resultado que você quer e depois o relatório do que está protegido e do que falta.

## O que cada projeto ganha

- O diagnóstico das sete proteções, cada uma com arquivo e linha como prova.
- `contrato-do-resultado.md`, a regra escrita do que é um resultado certo.
- `ferramentas-de-verificacao/`, as conferências que o agente escreve para o seu caso. A skill traz o método, não conferências prontas.
- Um bloco curto e marcado no seu `CLAUDE.md` ou `AGENTS.md` [o arquivo de instruções que a IA lê], sem apagar o que já existe.
- `.governanca/`, o diagnóstico salvo, colocado na lista do que não vai para o GitHub.

## O que vem neste repositório

| Item | Para que serve |
|---|---|
| `SKILL.md` | O método que o agente segue. |
| `references/` | Roteiro de entrevista, catálogo de proteções e receitas. |
| `scripts/auditar.py` | Lista arquivos candidatos para cada proteção. Candidato não é veredito. |
| `scripts/estado.py` | Registra o diagnóstico e recusa prova inválida. |
| `evals/` | Pedidos de exemplo usados para testar a skill. |
| `instalar.py`, `instalar.sh` | Instalador. |

## Funciona bem com

As três skills são usadas nesta ordem:

1. [Criador de Projetos](https://github.com/Hackerdomarketing/criador-de-projetos-no-claude-code) cria as pastas.
2. [Nomenclatura](https://github.com/Hackerdomarketing/mestre-em-nomeclatura-e-organizacao-de-pastas-e-arquivos) dá nome ao que vai dentro delas.
3. Arquitetura de Diretrizes de Projetos de IA instala as conferências por cima, aproveitando o `CONTEXT.md` que a primeira deixa.

Cada uma também funciona sozinha.

## Limites

- Não é auditoria de segurança nem revisão avulsa de código.
- Os scripts conferem que a prova citada existe. Se ela é suficiente continua sendo julgamento, seu e do agente.
- O instalador foi testado em Mac.

## Autoria e licença

De Rafa Marks. [Licença MIT](LICENSE).

O método foi estudado a partir do [Archify](https://github.com/tt-a1i/archify) 3.2.0, de tt-a1i (Apache-2.0).
