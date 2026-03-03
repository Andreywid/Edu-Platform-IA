from typing import Literal
from app.prompts.builders import (
    build_conceptual,
    build_practical,
    build_reflection,
    build_visual_summary,
)

# Tipo que representa os 4 conteúdos suportados
ContentType = Literal["conceptual", "practical", "reflection", "visual_summary"]

# Labels legíveis para exibição na interface
CONTENT_TYPE_LABELS = {
    "conceptual":     "Explicação Conceitual",
    "practical":      "Exemplos Práticos",
    "reflection":     "Perguntas de Reflexão",
    "visual_summary": "Resumo Visual",
}

# Mapa de tipo → função construtora
_BUILDERS = {
    "conceptual":     build_conceptual,
    "practical":      build_practical,
    "reflection":     build_reflection,
    "visual_summary": build_visual_summary,
}


# Ponto de entrada único: recebe perfil do aluno, tópico e tipo, retorna prompt completo
def build_prompt(student: dict, topic: str, content_type: ContentType, version: str = "v1") -> str:
    builder = _BUILDERS.get(content_type)
    if not builder:
        raise ValueError(
            f"Tipo inválido: '{content_type}'. "
            f"Opções: {list(_BUILDERS.keys())}"
        )
    return builder(student, topic, version)