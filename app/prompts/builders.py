"""
Construtores de Prompt
-----------------------
Uma funcao por tipo de conteudo, versao v1 (base) com chain-of-thought.
"""

from app.prompts.persona   import get_persona
from app.prompts.adapters  import get_style_instructions, get_complexity_guide, get_bloom_level


def build_conceptual(student: dict, topic: str, version: str = "v1") -> str:
    persona    = get_persona()
    style      = get_style_instructions(student["learning_style"])
    complexity = get_complexity_guide(student["knowledge_level"], student["age"])
    interests  = ', '.join(student.get('interests', []))

    return f"""{persona}

[CONTEXTO DO ALUNO]
- Nome: {student['name']} | Idade: {student['age']} anos
- Nivel: {student['knowledge_level']} | Estilo: {student['learning_style']}
- Interesses: {interests}

[TAREFA]
Explique o topico "{topic}" para {student['name']}.

[ESTILO DE LINGUAGEM]
{style}

[COMPLEXIDADE]
{complexity}

[CHAIN-OF-THOUGHT - pense passo a passo antes de escrever]
1. O que {student['name']} ja deve saber dado seu nivel?
2. Qual a melhor analogia para esse perfil?
3. Qual a sequencia logica de sub-conceitos?
4. Quais pontos podem causar confusao?

[FORMATO DE SAIDA]
- Titulo: "Entendendo {topic}"
- Introducao: gancho que desperte curiosidade (2-3 frases)
- Desenvolvimento: 3-4 paragrafos construindo o conceito gradualmente
- Conclusao: sintese dos pontos-chave em 1 paragrafo

Escreva apenas a explicacao final, sem mostrar o raciocinio interno."""


def build_practical(student: dict, topic: str, version: str = "v1") -> str:
    persona   = get_persona()
    interests = ', '.join(student.get('interests', ['cotidiano']))

    return f"""{persona}

[PERFIL DO ALUNO]
Nome: {student['name']} | Idade: {student['age']} anos
Nivel: {student['knowledge_level']} | Estilo: {student['learning_style']}
Interesses: {interests}

[TAREFA]
Crie 3 exemplos praticos de "{topic}" especialmente para {student['name']}.

[REGRAS]
1. Cada exemplo DEVE conectar "{topic}" a um dos interesses ({interests})
2. Progressao do mais simples ao mais desafiador
3. Use situacoes concretas, nao abstracoes
4. Vocabulario adequado para {student['age']} anos

[FORMATO]
Exemplo [N]: [titulo curto]
Situacao: [contexto real ligado aos interesses]
Aplicacao: [como o conceito aparece aqui]
Desafio: [atividade curta para o aluno tentar]"""


def build_reflection(student: dict, topic: str, version: str = "v1") -> str:
    persona = get_persona()
    bloom   = get_bloom_level(student["knowledge_level"])

    return f"""{persona}

[ALUNO]
{student['name']}, {student['age']} anos, nivel {student['knowledge_level']}.

[TAREFA]
Crie 5 perguntas de reflexao sobre "{topic}" para {student['name']}.

[NIVEL COGNITIVO ALVO - Taxonomia de Bloom]
{bloom}

[TIPOS DE PERGUNTA - um de cada]
- Compreensao:     "O que significa...?" / "Como funciona...?"
- Conexao:         "Como isso se relaciona com...?"
- Aplicacao:       "Onde voce ve isso no seu dia a dia?"
- Analise critica: "Por que isso importa? E se fosse diferente?"
- Sintese:         "Como voce explicaria isso para um amigo?"

[FORMATO]
Liste as 5 perguntas numeradas com uma linha explicando o que cada uma estimula."""


def build_visual_summary(student: dict, topic: str, version: str = "v1") -> str:
    persona = get_persona()

    return f"""{persona}

[ALUNO]
{student['name']}, {student['age']} anos, nivel {student['knowledge_level']}, estilo {student['learning_style']}.

[TAREFA]
Crie um resumo visual de "{topic}" para {student['name']}.

[FORMATO - Mapa Mental ASCII]
                    [  {topic}  ]
           _________________|_________________
           |                |                |
    [SUBTOPICO 1]    [SUBTOPICO 2]    [SUBTOPICO 3]
         |                |                |
    [detalhe]        [detalhe]        [detalhe]

Apos o mapa:
LEGENDA: 3-5 conceitos-chave em uma linha cada
FATOS RAPIDOS: 3 curiosidades sobre "{topic}"

Profundidade do mapa: adequada ao nivel {student['knowledge_level']}."""
