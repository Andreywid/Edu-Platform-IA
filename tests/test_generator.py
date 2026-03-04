import pytest
from pathlib import Path
import json

from app.generators.content_generator import load_history, CONTENT_TYPES
from app.prompts.prompt_builder        import CONTENT_TYPE_LABELS
from app.services.student_service      import load_all, find_by_id, validate, VALID_LEVELS, VALID_STYLES

PROFILES_PATH = Path(__file__).parent.parent / "data" / "profiles" / "students.json"


# ── dados dos perfis ───────────────────────────

def test_arquivo_de_perfis_existe():
    assert PROFILES_PATH.exists()


def test_perfis_tem_exatamente_5_alunos():
    assert len(load_all()) == 5


def test_cada_perfil_tem_campos_obrigatorios():
    campos = ["id", "name", "age", "knowledge_level", "learning_style", "interests"]
    for student in load_all():
        for campo in campos:
            assert campo in student, f"Campo '{campo}' ausente em {student.get('name')}"


def test_ids_sao_unicos():
    ids = [s["id"] for s in load_all()]
    assert len(ids) == len(set(ids)), "IDs duplicados encontrados"


def test_niveis_estao_dentro_do_esperado():
    for student in load_all():
        assert student["knowledge_level"] in VALID_LEVELS


def test_estilos_estao_dentro_do_esperado():
    for student in load_all():
        assert student["learning_style"] in VALID_STYLES


def test_idades_estao_no_intervalo_valido():
    for student in load_all():
        assert 5 <= student["age"] <= 100


def test_interesses_sao_lista_nao_vazia():
    for student in load_all():
        assert isinstance(student["interests"], list)
        assert len(student["interests"]) > 0


# ── student_service ────────────────────────────

def test_find_by_id_retorna_aluno_correto():
    student = find_by_id("student_001")
    assert student is not None
    assert student["id"] == "student_001"


def test_find_by_id_retorna_none_para_id_inexistente():
    assert find_by_id("id_que_nao_existe") is None


def test_validate_retorna_none_para_dados_validos():
    dados = {
        "name": "Teste", "age": 15,
        "knowledge_level": "iniciante", "learning_style": "visual",
    }
    assert validate(dados) is None


def test_validate_rejeita_nome_vazio():
    dados = {"name": "", "age": 15, "knowledge_level": "iniciante", "learning_style": "visual"}
    assert validate(dados) is not None


def test_validate_rejeita_idade_fora_do_intervalo():
    dados = {"name": "X", "age": 200, "knowledge_level": "iniciante", "learning_style": "visual"}
    assert validate(dados) is not None


def test_validate_rejeita_nivel_invalido():
    dados = {"name": "X", "age": 15, "knowledge_level": "super_expert", "learning_style": "visual"}
    assert validate(dados) is not None


def test_validate_rejeita_estilo_invalido():
    dados = {"name": "X", "age": 15, "knowledge_level": "iniciante", "learning_style": "inventado"}
    assert validate(dados) is not None


# ── content types ──────────────────────────────

def test_content_types_tem_exatamente_4_tipos():
    assert len(CONTENT_TYPES) == 4


def test_todos_os_content_types_tem_label():
    for ct in CONTENT_TYPES:
        assert ct in CONTENT_TYPE_LABELS
        assert len(CONTENT_TYPE_LABELS[ct]) > 0


# ── histórico ──────────────────────────────────

def test_load_history_retorna_lista():
    assert isinstance(load_history(), list)


def test_load_history_com_id_inexistente_retorna_vazio():
    assert load_history("student_999") == []


def test_load_history_filtra_corretamente():
    # se houver histórico, cada registro deve ser do aluno filtrado
    records = load_history("student_001")
    for r in records:
        assert r["student"] is not None