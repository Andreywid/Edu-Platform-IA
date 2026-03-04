import pytest
from app.prompts.prompt_builder import build_prompt, CONTENT_TYPE_LABELS
from app.prompts.adapters        import get_style_instructions, get_complexity_guide, get_bloom_level
from app.prompts.persona         import get_persona

STUDENT_INICIANTE = {
    "id": "student_001", "name": "Ana Lima", "age": 10,
    "knowledge_level": "iniciante", "learning_style": "visual",
    "interests": ["desenho", "animais"],
}
STUDENT_AVANCADO = {
    "id": "student_002", "name": "Carlos Souza", "age": 22,
    "knowledge_level": "avançado", "learning_style": "leitura-escrita",
    "interests": ["programação", "filosofia"],
}

TOPIC = "fotossíntese"


# ── persona ────────────────────────────────────

def test_persona_contem_nome_do_professor():
    assert "Mestre Edu" in get_persona()


def test_persona_menciona_pedagogia():
    # garante que a persona estabelece autoridade pedagógica
    persona = get_persona().lower()
    assert "pedagogia" in persona or "professor" in persona


# ── adapters: VARK ─────────────────────────────

def test_estilo_visual_menciona_elementos_visuais():
    instrucoes = get_style_instructions("visual").lower()
    assert any(w in instrucoes for w in ["diagrama", "visual", "bloco", "título"])


def test_estilo_auditivo_menciona_narrativa():
    instrucoes = get_style_instructions("auditivo").lower()
    assert any(w in instrucoes for w in ["voz", "narrativ", "conversacion", "ritmo"])


def test_estilo_cinestetico_menciona_pratica():
    instrucoes = get_style_instructions("cinestésico").lower()
    assert any(w in instrucoes for w in ["prático", "hands-on", "ação", "físic"])


def test_estilo_desconhecido_retorna_fallback():
    # estilo inválido deve retornar o fallback sem lançar erro
    resultado = get_style_instructions("estilo_invalido")
    assert isinstance(resultado, str)
    assert len(resultado) > 0


# ── adapters: Bloom ────────────────────────────

def test_bloom_iniciante_referencia_niveis_baixos():
    nivel = get_bloom_level("iniciante").lower()
    assert any(w in nivel for w in ["lembrança", "compreensão", "1", "2"])


def test_bloom_avancado_referencia_niveis_altos():
    nivel = get_bloom_level("avançado").lower()
    assert any(w in nivel for w in ["síntese", "avaliação", "5", "6"])


def test_complexity_iniciante_crianca_usa_linguagem_simples():
    guia = get_complexity_guide("iniciante", age=8).lower()
    assert any(w in guia for w in ["simples", "infantil", "cotidiano", "jargão"])


def test_complexity_avancado_permite_terminologia_tecnica():
    guia = get_complexity_guide("avançado", age=25).lower()
    assert any(w in guia for w in ["técnica", "teóric", "interdiscipl", "edge"])


# ── build_prompt: estrutura ────────────────────

def test_prompt_contem_persona():
    prompt = build_prompt(STUDENT_INICIANTE, TOPIC, "conceptual")
    assert "Mestre Edu" in prompt


def test_prompt_contem_nome_do_aluno():
    prompt = build_prompt(STUDENT_INICIANTE, TOPIC, "conceptual")
    assert STUDENT_INICIANTE["name"] in prompt


def test_prompt_contem_topico():
    for content_type in CONTENT_TYPE_LABELS:
        prompt = build_prompt(STUDENT_INICIANTE, TOPIC, content_type)
        assert TOPIC in prompt, f"Tópico ausente no prompt do tipo '{content_type}'"


def test_todos_os_tipos_geram_prompt_substantivo():
    for content_type in CONTENT_TYPE_LABELS:
        prompt = build_prompt(STUDENT_INICIANTE, TOPIC, content_type)
        assert len(prompt) > 200, f"Prompt do tipo '{content_type}' é muito curto"


def test_tipo_invalido_lanca_value_error():
    with pytest.raises(ValueError, match="Tipo inválido"):
        build_prompt(STUDENT_INICIANTE, TOPIC, "tipo_inexistente")


# ── build_prompt: adaptação ao perfil ──────────

def test_v2_e_diferente_de_v1():
    v1 = build_prompt(STUDENT_INICIANTE, TOPIC, "conceptual", version="v1")
    v2 = build_prompt(STUDENT_INICIANTE, TOPIC, "conceptual", version="v2")
    assert v1 != v2


def test_v2_menciona_few_shot():
    # v2 deve conter exemplo de referência (few-shot)
    v2 = build_prompt(STUDENT_INICIANTE, TOPIC, "conceptual", version="v2")
    assert any(w in v2.lower() for w in ["exemplo", "few-shot", "referência"])


def test_prompt_iniciante_diferente_de_avancado():
    p_iniciante = build_prompt(STUDENT_INICIANTE, TOPIC, "conceptual")
    p_avancado  = build_prompt(STUDENT_AVANCADO,  TOPIC, "conceptual")
    assert p_iniciante != p_avancado


def test_prompt_visual_diferente_de_leitura_escrita():
    p_visual  = build_prompt(STUDENT_INICIANTE, TOPIC, "practical")
    p_leitura = build_prompt({**STUDENT_INICIANTE, "learning_style": "leitura-escrita"}, TOPIC, "practical")
    assert p_visual != p_leitura


def test_prompt_reflection_menciona_bloom():
    prompt = build_prompt(STUDENT_INICIANTE, TOPIC, "reflection").lower()
    assert "bloom" in prompt


def test_prompt_visual_summary_menciona_mapa():
    prompt = build_prompt(STUDENT_INICIANTE, TOPIC, "visual_summary").lower()
    assert any(w in prompt for w in ["mapa", "ascii", "visual"])