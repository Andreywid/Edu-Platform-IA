# Retorna instruções de linguagem baseadas no estilo de aprendizado (modelo VARK)
def get_style_instructions(style: str) -> str:
    instructions = {
        "visual": (
            "Use diagramas textuais, listas organizadas, analogias visuais e "
            "estruture o conteúdo em blocos claramente separados com títulos. "
            "Prefira comparações com imagens mentais."
        ),
        "auditivo": (
            "Escreva como se estivesse explicando em voz alta. Use ritmo narrativo, "
            "repetições estratégicas, metáforas sonoras e linguagem conversacional. "
            "Conecte ideias com transições claras como 'então', 'portanto', 'perceba que'."
        ),
        "leitura-escrita": (
            "Seja preciso e detalhado. Use terminologia técnica com definições, "
            "listas numeradas, referências cruzadas e estrutura formal com seções bem demarcadas."
        ),
        "cinestésico": (
            "Foque em experiências práticas, atividades hands-on e exemplos do mundo real. "
            "Use verbos de ação, desafios e situações onde o aluno 'faça' algo mentalmente. "
            "Conecte conceitos a sensações e experiências físicas."
        ),
    }
    return instructions.get(style, instructions["leitura-escrita"])


# Retorna diretrizes de complexidade baseadas no nível e idade (Taxonomia de Bloom)
def get_complexity_guide(level: str, age: int) -> str:
    if level == "iniciante":
        if age <= 12:
            return (
                "Use linguagem simples, frases curtas e vocabulário do cotidiano infantil. "
                "Analogias com brinquedos, animais ou situações familiares. Evite jargão técnico."
            )
        return (
            "Introduza conceitos do zero, sem assumir conhecimento prévio. "
            "Defina todos os termos técnicos na primeira vez que aparecerem. "
            "Use analogias do dia a dia."
        )

    if level == "intermediário":
        return (
            "Assuma conhecimento básico sobre o tema. Aprofunde detalhes e nuances. "
            "Conecte o novo conteúdo a conceitos que o aluno já conhece. "
            "Introduza terminologia técnica com contextualização."
        )

    # avançado
    return (
        "Use terminologia técnica sem simplificações excessivas. Explore edge cases, "
        "implicações teóricas e conexões interdisciplinares. "
        "Questione suposições e apresente perspectivas contraditórias quando relevante."
    )


# Retorna o nível cognitivo alvo baseado no nível do aluno (Taxonomia de Bloom)
def get_bloom_level(level: str) -> str:
    levels = {
        "iniciante":    "lembrança e compreensão (Bloom: níveis 1-2). Perguntas que verificam entendimento básico.",
        "intermediário":"aplicação e análise (Bloom: níveis 3-4). Perguntas que conectam conceitos e pedem análise.",
        "avançado":     "síntese e avaliação (Bloom: níveis 5-6). Perguntas que desafiam premissas e exigem julgamento crítico.",
    }
    return levels.get(level, levels["iniciante"])