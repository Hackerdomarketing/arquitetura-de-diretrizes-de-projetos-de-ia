# Roteiro de entrevista

A entrevista não é coleta de requisito: é o momento em que a pessoa decide o que é "pronto". Sem ela, o agente implementa a governança que ele acha que a pessoa quer — e ela descobre depois que não era.

## Princípios

1. **Perguntar o que não dá para ler.** Tudo que está no código, no git ou nos docs a pessoa não precisa responder. Perguntar o que só ela sabe: intenção, dor, critério, prioridade.
2. **Uma decisão por pergunta.** Pergunta composta vira resposta parcial e o agente completa o resto sozinho.
3. **Dizer para que serve a pergunta.** "Preciso disso para decidir se o portão roda no navegador ou só valida o arquivo" rende resposta melhor que "qual é o ambiente?".
4. **Oferecer um rascunho quando a pessoa não tem.** Pergunta aberta trava; rascunho curto destrava.
5. **Nunca inventar a resposta.** Se a pessoa não souber, marcar como desconhecido e seguir com o que é possível.

## Etapa 0: enquadrar

Antes de perguntar, ler o `CONTEXT.md`. Se o Criador de Projetos já entrevistou a pessoa, reaproveitar o que está lá e perguntar só o que falta: é uma entrevista só, em lotes de no máximo 4.

| Pergunta | Por que perguntar |
|----------|-------------------|
| O que exatamente está sendo construído, e o que ele produz? | Define o artefato, e sem artefato não há contrato |
| Quem consome o resultado: pessoa, outro agente ou sistema? | Define o ambiente real e a regra de resposta |
| O que já existe hoje, e o que já foi tentado? | Evita refazer o que já funcionou e repetir o que já falhou |
| O que é "pronto" para você? | É o critério contra o qual tudo será medido |
| O que mais irrita quando isso falha? | Aponta a lacuna prioritária |

Se a pessoa não souber dizer o que é "pronto", propor três critérios concretos e pedir que escolha um ou escreva o seu. Exemplos: "roda sem erro em três casos reais", "outro agente consegue usar sem perguntar nada", "o resultado abre e se lê em menos de 10 segundos".

## Etapa 4: por pilar

### Contrato do resultado

- "Existe algum formato que você considera o resultado certo? Um arquivo, uma estrutura, um exemplo?"
- "O que um resultado válido nunca pode ter?"
- Material a pedir: um exemplo bom, um exemplo ruim e o motivo de ser ruim.

Se não houver: escrever um rascunho de contrato com os campos que aparecem nos exemplos que a pessoa tem e pedir confirmação campo a campo.

### Caminho único de entrega

- "Hoje, quem entrega isso? Uma pessoa, um comando, um agente?"
- "Existe algum passo que as pessoas pulam porque é chato?"
- Material a pedir: o comando ou rotina atual, mesmo que seja uma lista de passos manuais.

Se não houver: propor um único comando que rode a cadeia e perguntar se o nome faz sentido para ela.

### Portões em cadeia

- "O que você confere hoje antes de dizer que está pronto?"
- "Qual dessas conferências já te pegou um erro de verdade?"
- Material a pedir: a lista de verificações que ela faz no olho.

Se não houver: propor a ordem canônica (contrato, publicação, artefato, ambiente) e perguntar qual delas ela quer primeiro.

### Portão no ambiente real

- "Onde esse resultado vai ser usado de verdade? Navegador, terminal, planilha, celular?"
- "Já aconteceu de passar na verificação e quebrar no uso? O que era?"
- Material a pedir: um caso real de uso, com o ambiente, e uma forma de rodar esse caso.

Se não houver: propor o ambiente mais próximo do uso e perguntar se ela tem como rodar ali.

### Recibo preso aos bytes

- "Você precisa provar para alguém que isso foi verificado? Para quem, e o que essa pessoa pergunta?"
- "O que você gostaria de ver no recibo para confiar sem abrir o resultado?"
- Material a pedir: um exemplo de relatório que ela já confia — de qualquer outra ferramenta.

Se não houver: mostrar um recibo mínimo de exemplo e perguntar o que sobra e o que falta.

### Limite de reparo

A regra já está decidida: no máximo 2 tentativas iguais, depois mudar de rota, e só parar e contar após 7 rotas diferentes (ou antes, se precisar de senha, código, CAPTCHA ou houver risco de dano). Perguntar só o que for próprio do projeto:

- "Existe algum conserto que o agente nunca pode tentar sozinho, por risco de estragar algo?"
- Material a pedir: nenhum.

Se ela não souber: aplicar a regra como está.

### Regra de resposta

- "O que o agente costuma afirmar que não é verdade?"
- "O que você quer ver sempre na resposta final, e o que te irrita ver repetido?"
- Material a pedir: uma resposta anterior que a pessoa achou boa e uma que achou ruim.

## Materiais que costumam faltar

Pedir explicitamente, dizendo para que serve cada um:

- **Um resultado bom de referência** — para o contrato e para os exemplos.
- **Um resultado ruim, com o motivo** — para os portões saberem o que medir.
- **A regra de negócio que ninguém escreveu** — costuma ser a fonte de metade dos erros.
- **O ambiente real de uso** — para o portão do ambiente real.
- **Quem vai operar** — pessoa ou agente, porque muda a regra de resposta.
- **O que já falhou antes** — para não repetir.

## Técnica do rascunho

Quando a pessoa não tem o material:

1. Escrever um rascunho de 3 a 5 linhas a partir do que ela já disse.
2. Mostrar como rascunho, com a pergunta: "isto está perto? o que você mudaria?"
3. Nunca promover o rascunho a regra sem confirmação explícita.
4. Registrar no estado como `parcial`, com a nota "rascunho aguardando confirmação".

## Como agrupar

- **Uma pergunta por vez** quando a resposta muda o rumo do trabalho.
- **Até quatro em lote** quando são independentes e a pessoa pode responder de uma vez.
- **Nunca mais que quatro** em um lote: a partir disso a pessoa responde só as primeiras.
- Começar cada resposta dizendo o que já foi decidido, para ela não repetir o que já respondeu.
- Falar em linguagem simples: termo técnico só com explicação entre colchetes e exemplo do dia a dia.

## O que nunca perguntar

- O que dá para ler no código, no git, nos docs ou nos testes.
- O que a pessoa já respondeu nesta conversa, no `CONTEXT.md` ou em outra sessão registrada no estado.
- Detalhe de implementação que é decisão técnica do agente — perguntar só o que muda o resultado para ela.
