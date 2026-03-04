# Notas de Engenharia de Prompt — EduPlatform IA

Esse documento explica as decisões técnicas por trás dos prompts do sistema.
Não é um tutorial de engenharia de prompt — é o registro do raciocínio que
levou às escolhas que estão no código.

---

## O problema central

O desafio não era só "gerar conteúdo educativo". Era gerar conteúdo que fosse
pedagogicamente adequado para perfis muito diferentes: uma criança de 10 anos
aprendendo fotossíntese de forma visual, e uma adulta de 23 anos aprendendo
inteligência artificial de forma cinestésica.

Prompt genérico não resolve isso. A resposta foi construir prompts em camadas,
onde cada camada tem uma responsabilidade específica.

---

## As técnicas e por que cada uma está aqui

### Persona Prompting

Todo prompt começa com o "Mestre Edu" — professor com doutorado, 15 anos de
experiência. A decisão de usar persona com credenciais específicas foi empírica:
sem persona, o modelo gerava respostas corretas mas sem voz pedagógica. Com
persona, o tom mudou — mais analogias, mais estrutura didática, mais consistência
entre os 4 tipos de conteúdo.

O persona é o mesmo em todos os prompts. A especialização vem das instruções
de tarefa, não de mudar quem está falando.

```
"Você é Mestre Edu, um professor experiente com doutorado em Pedagogia e
15 anos de experiência ensinando ciências, tecnologia e humanidades..."
```

### Context Setting + VARK

Cada prompt recebe o perfil completo do aluno. Mas a parte mais importante
não é passar os dados — é como eles são passados.

Ao invés de dizer `"estilo de aprendizado: visual"` e deixar o modelo
interpretar, o prompt traduz isso em instrução concreta:

```
"Use diagramas textuais, listas organizadas, analogias visuais e estruture
o conteúdo em blocos claramente separados com títulos."
```

A diferença é que um rótulo depende do modelo saber o que fazer com ele.
A instrução garante o comportamento independente do modelo.

O mesmo vale para nível de conhecimento combinado com idade. Um iniciante
de 10 anos e um iniciante de 25 anos precisam de linguagens diferentes —
isso está em `get_complexity_guide()` em `adapters.py`.

### Chain-of-Thought

CoT foi aplicado só no prompt conceitual, e tem um motivo específico para isso.

Explicações conceituais dependem de uma sequência de raciocínio: qual o ponto
de partida certo para esse aluno, qual analogia funciona para esse perfil, qual
a ordem dos sub-conceitos. O modelo precisa tomar essas decisões antes de escrever.

Nos outros tipos — exemplos práticos, reflexão, resumo visual — o formato de
saída já estrutura o raciocínio implicitamente. "3 exemplos com Situação /
Aplicação / Desafio" guia o modelo sem precisar de CoT explícito.

Na v1, o CoT é implícito: o modelo raciocina internamente, entrega só a resposta.
Na v2, é explícito: o modelo expõe o raciocínio em "PARTE 1" antes de escrever.

```
[CHAIN-OF-THOUGHT — PENSE PASSO A PASSO]
Antes de escrever a explicação final, raciocine internamente:
1. O que {nome} já deve saber dado seu nível?
2. Qual a melhor analogia ou metáfora para esse perfil?
3. Qual a sequência lógica de sub-conceitos a apresentar?
4. Quais pontos podem causar confusão e merecem atenção extra?
```

### Output Formatting

Sem formato especificado, o modelo varia estrutura entre chamadas. Às vezes
2 exemplos, às vezes 6. Às vezes com títulos, às vezes sem. Para um sistema
que precisa renderizar output na interface de forma previsível, isso é problema.

Especificar "3 exemplos" ou "5 perguntas" é intencional — pedidos vagos como
"alguns exemplos" resultam em variação que quebra a consistência do produto.

### Few-Shot (v2)

A v2 do prompt conceitual inclui um exemplo antes da tarefa. O exemplo escolhido
foi um iniciante de 12 anos aprendendo fotossíntese — distante o suficiente
para não contaminar o conteúdo gerado, mas próximo o suficiente para calibrar
tom e nível de engajamento.

O objetivo não é ensinar fotossíntese no prompt. É mostrar ao modelo o nível
de linguagem esperado antes de pedir a explicação real.

### Taxonomia de Bloom

Nas perguntas de reflexão, o nível do aluno não controla só dificuldade —
controla o tipo de operação cognitiva:

- iniciante → lembrança e compreensão (o que é, como funciona)
- intermediário → aplicação e análise (como se relaciona, onde aparece)
- avançado → síntese e avaliação (questionar premissas, julgar criticamente)

Isso é diferente de "perguntas mais difíceis". Um aluno avançado não precisa
de vocabulário mais técnico — precisa de perguntas que exijam julgamento,
não só conhecimento.

---

## Sobre a estrutura modular dos prompts

A decisão de separar persona, adapters e builders em arquivos distintos veio
de entender que são responsabilidades diferentes. VARK determina como comunicar,
Bloom determina o nível cognitivo da resposta, e a persona é uma decisão de
design que afeta todos os prompts igualmente. Colocar tudo junto tornaria difícil
ajustar um framework sem impactar o outro.

O `prompt_builder.py` ficou só como factory pública — quem importa o módulo
não precisa saber como os builders funcionam internamente.

---

## O que eu mudaria numa próxima versão

O cache usa MD5 do prompt como chave. Funciona, mas é rígido: qualquer mudança
no texto do prompt, mesmo um espaço, gera uma chave diferente e ignora o cache
existente. Para um sistema em produção, o ideal seria detecção semântica de
prompts similares — mas para o escopo do projeto, MD5 resolve bem o problema
de chamadas redundantes à API.

**Múltiplas personas.** Hoje o sistema tem só o Mestre Edu. Uma expansão natural
seria permitir que o professor fosse escolhido conforme o contexto — uma persona
mais técnica para programação, uma mais narrativa para história, uma mais lúdica
para crianças pequenas. A estrutura já suporta isso: `persona.py` bastaria receber
o contexto do tópico ou a faixa etária como parâmetro.

**Prompt de avaliação.** Os 4 tipos atuais geram conteúdo para o aluno consumir.
Um quinto tipo — avaliação — geraria questões com gabarito e critérios de correção
para o professor. A lógica pedagógica já está no sistema (Bloom, perfil do aluno),
seria só mais um builder em `builders.py`.

**Feedback adaptativo.** Com histórico de gerações salvo, seria possível passar
os materiais anteriores do aluno como contexto e pedir ao modelo que ajuste
o próximo prompt — se o aluno já viu fotossíntese de forma visual, o próximo
tópico relacionado poderia partir desse conhecimento ao invés de começar do zero.
O histórico já é persistido, falta só usá-lo como entrada do prompt.