# Catálogo de pilares

Cada pilar responde uma pergunta diferente. Um pilar sem critério objetivo vira opinião, e opinião não segura agente. Por isso cada um tem: o que é, a falha que evita, como saber se existe, como implementar e quando não se aplica.

As origens citedas são da skill Archify 3.2.0, de onde o método foi extraído. Use as origens como inspiração de forma, nunca como fato a copiar.

---

## 1. Contrato do resultado

**O que é.** Uma descrição declarativa que a máquina lê para decidir se um resultado é válido: schema JSON, spec, checklist numerado, estrutura de diretório, tipo de arquivo obrigatório.

**Falha que evita.** "O agente fez do jeito dele." Sem contrato, cada execução produz um resultado diferente e ninguém sabe qual é o certo — nem o próprio agente.

**Critério de "existe".** Existe um arquivo que a máquina lê para decidir validade, e existe um portão que o usa. Um README descrevendo o formato não conta. Um schema que ninguém roda também não.

**Como implementar.**
- Escrever o contrato antes do gerador, não depois.
- Fechar campos: `additionalProperties: false` impede o agente de inventar campo novo.
- Versionar o formato (`schema_version`) e ter migração quando ele mudar.
- Emitir diagnóstico com caminho, elemento e correção sugerida, para que o agente conserte sem ler o código.

**Em projeto que não é de programação** (copy, campanha, conteúdo), o contrato é `contrato-do-resultado.md` na raiz: seções obrigatórias, o que nunca pode ter e tamanho mínimo. Arquivo vazio ou sem as seções obrigatórias não passa. Essa conferência de tamanho e seções faz parte do mesmo portão do checklist de auditoria, quando houver um: não é um segundo portão. Em cliente recorrente, o contrato fica na raiz do cliente.

**Quando não se aplica.** Quando o resultado é uma conversa ou uma decisão da pessoa, sem artefato. Quase todo o resto tem contrato esperando para ser escrito.

**Origem.** `schemas/*.schema.json` — doze contratos com `additionalProperties: false` e `schema_version`.

---

## 2. Caminho único de entrega

**O que é.** Um comando que faz tudo: valida, constrói, publica, verifica e emite o recibo.

**Falha que evita.** O agente pular etapas "porque já sabe o que fazer" — exatamente o problema de usar só o que quer. Também evita o resultado produzido por cinco comandos manuais que ninguém repete igual.

**Critério de "existe".** Existe um comando documentado cujo resultado é o resultado final, e qualquer entrega feita por fora é tratada como não verificada.

**Como implementar.**
- Um entrypoint nomeado pelo que faz: `conferir-e-entregar`. Se o projeto já tem um comando que confere e entrega (`make check`, `npm run verify`), usar ele. Só se não existir, criar o script Python `conferir_e_entregar.py` em `ferramentas-de-verificacao/` (roda no Mac, Windows e Linux). Um alvo que só roda testes (`make test`) é um portão, não o comando único.
- Ele chama os portões em ordem; não documente "rode estes cinco comandos".
- Saída compacta legível em uma tela, mais um recibo completo para depurar.

**Quando não se aplica.** Quando o sistema é só leitura ou consulta.

**Origem.** O comando de fechamento de `bin/archify.mjs` — dezessete subcomandos, mas um único caminho de entrega.

---

## 3. Portões em cadeia que param no primeiro erro

**O que é.** Uma sequência de verificações, cada uma respondendo uma pergunta diferente, que interrompe na primeira falha.

**Falha que evita.** "Passou no teste" quando o teste mediu a coisa errada. E o conserto de um portão que mascara o anterior.

**Ordem canônica.**

| Portão | Pergunta | Custo |
|--------|----------|-------|
| Contrato | O pedido é válido? | Barato |
| Construção e publicação | O artefato existe e é o que foi pedido? | Médio |
| Artefato | O resultado é íntegro? | Médio |
| Ambiente real | Funciona onde vai ser usado? | Caro |

**Critério de "existe".** Os portões rodam em ordem, param no primeiro erro e cada um registra seu próprio resultado. Portão que só avisa e continua não é portão.

**Como implementar.**
- Uma função por portão; saída diferente de zero interrompe a cadeia.
- O recibo acumula o que passou, não só o que falhou.
- Não reaproveitar o mesmo portão duas vezes com nomes diferentes: isso é um portão só.

**Quando não se aplica.** Quando existe uma única verificação possível. Raro.

**Origem.** O script de fechamento da Archify — `validate` → `deliver` → `check` → `browser-check`, parando no primeiro que falha.

---

## 4. Portão no ambiente real

**O que é.** Pelo menos uma verificação que roda no ambiente de verdade onde o resultado vai ser usado: navegador real, CLI real, banco real, sistema de arquivos real.

**Falha que evita.** O resultado passar num substituto — renderizador de teste, mock, simulador — e quebrar no primeiro uso.

**Critério de "existe".** Existe uma verificação que abre ou usa o resultado final no ambiente real e mede algo concreto: tamanho, tempo, erro, contenção na tela, resposta do banco.

**Como implementar.**
- Preferir o driver nativo do ambiente (protocolo DevTools, CLI, SQL) a um framework pesado: menos dependência e controle total do que é medido.
- Medir o pior caso, não a média. O menor texto projetado importa mais que o texto médio.
- Tempo limite explícito e falha fechada: sem ambiente, o portão falha em vez de ser ignorado.

**Quando não se aplica.** Quando o resultado é um texto que ninguém executa — e mesmo aí vale um portão que abra o arquivo.

**Origem.** `bin/visual-check.mjs` — Chrome real via protocolo DevTools, sem Playwright nem Puppeteer, medindo quatro tamanhos de janela nos dois temas.

---

## 5. Recibo preso aos bytes

**O que é.** Um arquivo que declara o que foi verificado, com qual resultado, sobre quais bytes — hash do insumo e do resultado.

**Falha que evita.** "Está verificado" sem saber de quê. E evidência velha valendo para um artefato novo, que é a forma mais comum de mentira bem-intencionada.

**Critério de "existe".** O recibo tem o hash do que foi verificado. Se o artefato muda, a evidência antiga deixa de valer e a nova rodada ganha seu próprio arquivo de recibo.

**Como implementar.**
- Dois níveis: recibo compacto para ler em uma tela, recibo completo para depurar.
- Um arquivo por rodada, com o número no nome, junto do item: `<item>-recibo-rodada-2-AAAA-MM-DD.md` (rodada de revisão 2). Sem pasta por rodada. Com muitos itens (ex.: conteúdo diário), um registro por mês: `recibos-AAAA-MM.md`.
- Em cliente recorrente, o contrato fica no nível do cliente e o recibo é por campanha.
- Recibo nunca cita caminho de pasta confidencial.
- O recibo responde três perguntas: o que foi verificado, com que resultado, sobre quais bytes.

**Quando não se aplica.** Nunca. É o pilar mais barato e o que mais evita mentira.

**Origem.** Os resumos de fechamento em JSON da Archify e a seção "A new candidate at an existing output path" de `references/delivery-contract.md`.

---

## 6. Limite de reparo com escalonamento

**O que é.** Uma regra escrita de quantas tentativas de conserto são permitidas antes de parar e reportar.

**Falha que evita.** O agente em laço infinito de edição, ou inventando uma solução que esconde o problema em vez de resolvê-lo.

**Regra canônica.** No máximo 2 tentativas iguais por problema. Depois, mudar de rota: inspecionar a medição ou o contrato e tentar um caminho materialmente diferente. Cada rota materialmente diferente conta como uma das 7 rotas da regra "Sete rotas antes de desistir". Só parar e reportar a lacuna depois de 7 rotas — ou antes, apenas em bloqueio humano: senha, código, CAPTCHA ou risco de dano.

**Critério de "existe".** O limite está escrito em algum lugar que o agente lê, e o recibo mostra quantas rodadas houve.

**Como implementar.**
- Contar por problema (código + sujeito + evidência), nunca por número de erros: problema novo abre sua própria contagem.
- Escrever o limite junto da regra de reparo, não em um documento separado que ninguém abre.
- A saída do limite é um relatório de lacuna, não um silêncio.

**Quando não se aplica.** Nunca.

**Origem** (da forma; o número de tentativas acima é o que vale). `references/delivery-contract.md:11` — "If an issue survives two focused repairs, inspect measured geometry or the relevant contract; after one evidence-based retry, report the concrete gap."

---

## 7. Regra de resposta: verificado não é aprovado

**O que é.** Uma regra escrita sobre o que o agente pode afirmar: o que a máquina mediu, o que um olho aprovou e o que ninguém verificou.

**Falha que evita.** O agente dizer "está lindo" sobre algo que só passou num teste de geometria. É a falha que mais destrói confiança, porque só aparece depois.

**Critério de "existe".** As instruções do sistema alvo dizem explicitamente o que não pode ser afirmado sem ter sido feito, e o agente segue.

**Como implementar.**
- Escrever a proibição: "afirme revisão visual só quando ela aconteceu".
- Separar os vocabulários: verificado automaticamente, revisado, aprovado.
- Proibir recitar comandos, hashes e rodadas de reparo na resposta: eles ficam no recibo.

**Quando não se aplica.** Nunca.

**Origem.** `SKILL.md` da Archify: "claim visual inspection only when performed"; `visualReview: "not-requested"` não é aceitação visual.

---

## Como decidir que um pilar não se aplica

Só marcar `nao-se-aplica` quando a pessoa concordar e o motivo estiver escrito. Três perguntas antes:

1. Existe algum artefato que sai deste sistema? Se sim, contrato e recibo provavelmente se aplicam.
2. Alguém além de quem construiu vai usar o resultado? Se sim, caminho único e regra de resposta se aplicam.
3. O erro custa tempo, dinheiro ou confiança? Se sim, limite de reparo e ambiente real se aplicam.

Dúvida honesta: marcar `parcial` com a nota do que falta, não `nao-se-aplica`.

---

## Ordem de implementação

1. Contrato — sem ele, portão não tem o que medir.
2. Caminho único — sem ele, os portões existem mas ninguém roda.
3. Portões em cadeia — começando pelo mais barato.
4. Ambiente real — o mais caro; deixar por último evita medir algo que ainda muda.
5. Recibo — barato, e é o que transforma "eu acho" em "está provado".
6. Limite de reparo — só faz sentido depois que existe reparo.
7. Regra de resposta — por último, porque é a mais fácil de escrever e a mais fácil de abandonar.

---

## Opcionais: o que é livre depois do mínimo

Só implementar quando resolver uma falha observada. Governança sem falha observada é burocracia.

| Opcional | O que resolve | Quando aplicar | Origem na Archify |
|----------|--------------|----------------|-------------------|
| Publicação transacional | Duas escritas simultâneas no mesmo arquivo, ou queda no meio da publicação | Quando o resultado é escrito em disco e outros podem ler | `renderers/shared/atomic-output.mjs` — trava, identidade por inode, backup, diário |
| Congelamento de entradas | Publicar com base em material que mudou depois | Quando a entrada vem de repositório ou fonte externa | `explainer/sources.mjs` — hash de cada fonte, recusa publicar se mudou |
| Regras como fórmulas | Regra escrita como adjetivo que ninguém consegue verificar | Quando duas pessoas discordam do que é "bom" | `authoring-contract.md` — 6,5px × unidades + 21px de folga |
| Diagnóstico acionável | Erro que obriga a ler o código para entender | Quando o agente conserta no chute | `diagnostics.mjs` — código, caminho, sujeito, evidência, correções suportadas |
| Isolamento em processos filhos | Um componente com defeito derruba tudo | Quando um portão pode travar ou estourar memória | `bin/archify.mjs` — renderizadores e verificadores como processos separados |
| Caminho hostil | Nome de arquivo que funciona no Mac e quebra no Windows | Quando o agente gera o caminho | `output-path.mjs` — nomes reservados, `..`, controles, temporários |
| Triagem ou recomendação | Agente escolhe o caminho errado | Quando existe mais de um modo de operar | `recipes/scenarios.mjs` — o comando `guide` com pesos e confiança |
| Exemplos de referência | Agente inventa a forma do resultado | Quando existe um padrão de qualidade a imitar | `examples/` — produtos prontos e candidatos |
| Zero dependências | Instalação que falha em outra máquina | Quando a skill ou ferramenta é copiada entre ambientes | `package.json` sem dependências, sem build |
| Internacionalização | Interface presa a um idioma | Quando há usuário em outro idioma | `locales/` e `renderers/shared/i18n.mjs` |
| Migrações | Formato novo quebra o material antigo | Quando o contrato tem versão | `migrations/workflow-v2.mjs` |
| Versionamento com aviso | Usuário fica preso numa versão com defeito | Quando a ferramenta é distribuída | `skill-release.json` e `scripts/check-update.mjs` |

---

## Antipadrões

| Antipadrão | Por que é ruim | Fazer em vez disso |
|------------|----------------|--------------------|
| Portão que só avisa | Vira ruído e o agente ignora | Falhar com saída diferente de zero |
| Contrato escrito depois do gerador | O contrato vira descrição do que já existe | Escrever o contrato primeiro |
| Recibo sem hash | Não prova nada sobre bytes específicos | Incluir hash do insumo e do resultado |
| "Verificado" como sinônimo de "aprovado" | Mentira bem-intencionada | Vocabulário separado |
| Reparar sem limite | Laço infinito ou conserto que esconde o problema | 2 tentativas iguais, mudar de rota, reportar após 7 rotas |
| Governança para projeto de uma pessoa e uma execução de uma peça só | Custo sem retorno | Aplicar só o que já doeu. Várias peças da mesma campanha (anúncios, e-mails) contam como repetição: aplicar o mínimo |
| Aceitar arquivo vazio como entrega | O nome existe e o conteúdo não | Portão confere tamanho mínimo e seções obrigatórias |
