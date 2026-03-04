from app.prompts.persona   import get_persona
from app.prompts.adapters  import get_style_instructions, get_complexity_guide, get_bloom_level


# Prompt conceitual com Chain-of-Thought — instrui o modelo a raciocinar antes de responder
def build_conceptual(student: dict, topic: str, version: str = "v1") -> str:
    persona    = get_persona()
    style      = get_style_instructions(student["learning_style"])
    complexity = get_complexity_guide(student["knowledge_level"], student["age"])
    interests  = ', '.join(student.get('interests', []))

    if version == "v1":
        return f"""{persona}

[CONTEXTO DO ALUNO]
- Nome: {student['name']} | Idade: {student['age']} anos
- Nível: {student['knowledge_level']} | Estilo: {student['learning_style']}
- Interesses: {interests}

[TAREFA]
Explique o tópico "{topic}" para {student['name']}.

[ESTILO DE LINGUAGEM]
{style}

[COMPLEXIDADE]
{complexity}

[CHAIN-OF-THOUGHT — pense passo a passo antes de escrever]
1. O que {student['name']} já deve saber dado seu nível?
2. Qual a melhor analogia para esse perfil?
3. Qual a sequência lógica de sub-conceitos?
4. Quais pontos podem causar confusão?

[FORMATO DE SAÍDA]
- Título: "Entendendo {topic}"
- Introdução: gancho que desperte curiosidade (2-3 frases)
- Desenvolvimento: 3-4 parágrafos construindo o conceito gradualmente
- Conclusão: síntese dos pontos-chave em 1 parágrafo

Escreva apenas a explicação final, sem mostrar o raciocínio interno."""

    return f"""{persona}

[CONTEXTO DO ALUNO]
- Nome: {student['name']} | Idade: {student['age']} anos
- Nível: {student['knowledge_level']} | Estilo: {student['learning_style']}
- Interesses: {interests}

[EXEMPLO DE REFERÊNCIA — Few-Shot]
Para um aluno iniciante de 12 anos explicando "fotossíntese":
"🌿 Como as plantas fazem sua própria comida?
Imagina que você tivesse uma fábrica dentro de você que transformasse luz do sol em energia..."

[TAREFA]
Explique "{topic}" para {student['name']} com o mesmo nível de engajamento.

[CHAIN-OF-THOUGHT — responda em duas partes]
PARTE 1 — RACIOCÍNIO (visível):
Analise: (a) conhecimento prévio esperado, (b) melhor ponto de entrada, (c) possíveis dificuldades

PARTE 2 — EXPLICAÇÃO FINAL:
[Título criativo] → [Introdução com gancho] → [3-4 parágrafos] → [Síntese]

[RESTRIÇÕES]
{style}
{complexity}"""


# Prompt prático com exemplos conectados aos interesses pessoais do aluno
def build_practical(student: dict, topic: str, version: str = "v1") -> str:
    persona   = get_persona()
    interests = ', '.join(student.get('interests', ['cotidiano']))

    if version == "v1":
        return f"""{persona}

[PERFIL DO ALUNO]
Nome: {student['name']} | Idade: {student['age']} anos
Nível: {student['knowledge_level']} | Estilo: {student['learning_style']}
Interesses: {interests}

[TAREFA]
Crie 3 exemplos práticos de "{topic}" especialmente para {student['name']}.

[REGRAS]
1. Cada exemplo DEVE conectar "{topic}" a um dos interesses ({interests})
2. Progressão do mais simples ao mais desafiador
3. Use situações concretas, não abstrações
4. Vocabulário adequado para {student['age']} anos

[FORMATO]
📌 Exemplo [N]: [título curto]
Situação: [contexto real ligado aos interesses]
Aplicação: [como o conceito aparece aqui]
Desafio: [atividade curta para o aluno tentar]"""

    style_hint = {
        "visual":          "→ Use tabelas comparativas e esquemas visuais",
        "auditivo":        "→ Narre como mini-histórias com começo, meio e fim",
        "leitura-escrita": "→ Inclua exercícios escritos ou de pesquisa",
        "cinestésico":     "→ Proponha experimentos ou simulações físicas",
    }.get(student["learning_style"], "")

    return f"""{persona}

[PERFIL DO ALUNO]
{student['name']}, {student['age']} anos, nível {student['knowledge_level']}.
Estilo de aprendizado: {student['learning_style']} — {style_hint}
Interesses: {interests}

[TAREFA]
Crie 3 exemplos práticos altamente contextualizados de "{topic}" para {student['name']}.

[FORMATO]
### Exemplo [N] — [título ligado aos interesses]
**Cenário real:** [situação do dia a dia de {student['name']}]
**O conceito em ação:** [como "{topic}" aparece aqui]
**Experimente:** [ação prática que o aluno pode fazer agora]
**Reflexão:** [pergunta curta para fixar o aprendizado]"""


# Prompt de reflexão calibrado pela Taxonomia de Bloom conforme nível do aluno
def build_reflection(student: dict, topic: str, version: str = "v1") -> str:
    persona    = get_persona()
    bloom      = get_bloom_level(student["knowledge_level"])
    interests  = ', '.join(student.get('interests', []))

    if version == "v1":
        return f"""{persona}

[ALUNO]
{student['name']}, {student['age']} anos, nível {student['knowledge_level']}.

[TAREFA]
Crie 5 perguntas de reflexão sobre "{topic}" para {student['name']}.

[NÍVEL COGNITIVO ALVO — Taxonomia de Bloom]
{bloom}

[TIPOS DE PERGUNTA — um de cada]
- Compreensão:     "O que significa...?" / "Como funciona...?"
- Conexão:         "Como isso se relaciona com...?"
- Aplicação:       "Onde você vê isso no seu dia a dia?"
- Análise crítica: "Por que isso importa? E se fosse diferente?"
- Síntese:         "Como você explicaria isso para um amigo?"

[FORMATO]
Liste as 5 perguntas numeradas com uma linha explicando o que cada uma estimula."""

    return f"""{persona}

[PERFIL COGNITIVO]
{student['name']} | {student['age']} anos | nível {student['knowledge_level']}
Estilo: {student['learning_style']} | Interesses: {interests}

[META PEDAGÓGICA]
Ative: {bloom}
Conecte "{topic}" aos interesses de {student['name']} sempre que possível.

[PROGRESSÃO]
5 perguntas do mais simples ao mais desafiador.
A última deve ser genuinamente difícil até para experts.

[FORMATO]
❓ **Pergunta [N]:** [pergunta]
🎯 *Objetivo:* [habilidade cognitiva desenvolvida]
💡 *Dica:* [pista sutil que guia sem entregar a resposta]"""


# Prompt visual com mapa mental ASCII adaptado ao estilo e nível do aluno
def build_visual_summary(student: dict, topic: str, version: str = "v1") -> str:
    persona = get_persona()

    if version == "v1":
        return f"""{persona}

[ALUNO]
{student['name']}, {student['age']} anos, nível {student['knowledge_level']}, estilo {student['learning_style']}.

[TAREFA]
Crie um resumo visual de "{topic}" para {student['name']}.

[FORMATO — Mapa Mental ASCII]
                    ┌─────────────────┐
                    │   [{topic}]     │
                    └────────┬────────┘
           ┌─────────────────┼─────────────────┐
           ▼                 ▼                 ▼
    [SUBTÓPICO 1]     [SUBTÓPICO 2]     [SUBTÓPICO 3]
         │                  │                  │
    [detalhe]          [detalhe]          [detalhe]

Após o mapa:
📝 LEGENDA: 3-5 conceitos-chave em uma linha cada
⚡ FATOS RÁPIDOS: 3 curiosidades sobre "{topic}"

Profundidade do mapa: adequada ao nível {student['knowledge_level']}."""

    style_hint = {
        "visual":          "Use ícones ASCII (★ ● ▶ ✓) para destacar informações",
        "auditivo":        "Organize como roteiro/narrativa com marcadores",
        "leitura-escrita": "Use índice numerado e definições precisas",
        "cinestésico":     "Inclua passo a passo de como aplicar o conhecimento",
    }.get(student["learning_style"], "")

    return f"""{persona}

[ALUNO]
{student['name']} | nível {student['knowledge_level']} | estilo {student['learning_style']}
Instrução de estilo: {style_hint}

[TAREFA AVANÇADA]
Crie um resumo visual COMPLETO de "{topic}" com 4 seções:

1. MAPA MENTAL ASCII — hierárquico, mínimo 3 níveis de profundidade
2. LINHA DO TEMPO — se o tópico tiver dimensão histórica ou sequencial
3. TABELA COMPARATIVA — se houver conceitos contrastantes
4. GLOSSÁRIO VISUAL — termos-chave em formato de fichas rápidas

Separe cada seção com uma linha divisória clara."""