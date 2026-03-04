from flask import Blueprint, request, jsonify

from app.services      import student_service
from app.generators.content_generator import (
    generate_content,
    generate_full_material,
    compare_prompt_versions,
    load_history,
    CONTENT_TYPES,
)
from app.utils.api_client import cache_stats, clear_cache

api = Blueprint("api", __name__, url_prefix="/api")


# Gera um tipo específico de conteúdo ou o material completo (4 tipos)
@api.route("/generate", methods=["POST"])
def generate():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Payload JSON inválido"}), 400

    missing = [f for f in ["student_id", "topic"] if not data.get(f)]
    if missing:
        return jsonify({"error": f"Campos obrigatórios ausentes: {missing}"}), 400

    student = student_service.find_by_id(data["student_id"])
    if not student:
        return jsonify({"error": "Aluno não encontrado"}), 404

    topic        = data["topic"].strip()
    version      = data.get("version", "v1")
    content_type = data.get("content_type")
    use_cache    = data.get("use_cache", True)

    try:
        if content_type:
            if content_type not in CONTENT_TYPES:
                return jsonify({"error": f"Tipo inválido. Opções: {CONTENT_TYPES}"}), 400
            result = generate_content(student, topic, content_type, version, use_cache)
        else:
            result = generate_full_material(student, topic, version, use_cache)

        return jsonify({"success": True, "data": result})

    except EnvironmentError as e:
        return jsonify({"error": str(e), "type": "config_error"}), 500
    except RuntimeError as e:
        return jsonify({"error": str(e), "type": "api_error"}), 502
    except Exception as e:
        return jsonify({"error": f"Erro interno: {e}"}), 500


# Gera e retorna comparativo entre versões v1 e v2 para um tipo de conteúdo
@api.route("/compare", methods=["POST"])
def compare():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Payload JSON inválido"}), 400

    missing = [f for f in ["student_id", "topic", "content_type"] if not data.get(f)]
    if missing:
        return jsonify({"error": f"Campos obrigatórios ausentes: {missing}"}), 400

    student = student_service.find_by_id(data["student_id"])
    if not student:
        return jsonify({"error": "Aluno não encontrado"}), 404

    try:
        result = compare_prompt_versions(student, data["topic"], data["content_type"])
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Retorna a lista completa de alunos cadastrados
@api.route("/students", methods=["GET"])
def get_students():
    return jsonify(student_service.load_all())


# Cria e persiste um novo perfil de aluno
@api.route("/students", methods=["POST"])
def create_student():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Payload JSON inválido"}), 400

    error = student_service.validate(data)
    if error:
        return jsonify({"error": error}), 400

    student = student_service.add(data)
    return jsonify({"success": True, "student": student}), 201


# Retorna estatísticas do cache atual
@api.route("/cache", methods=["GET"])
def get_cache_stats():
    return jsonify(cache_stats())


# Remove todos os arquivos de cache
@api.route("/cache", methods=["DELETE"])
def delete_cache():
    removed = clear_cache()
    return jsonify({"removed": removed, "message": f"{removed} entradas removidas do cache."})


# Retorna histórico de materiais gerados, filtrado por aluno se informado
@api.route("/history", methods=["GET"])
def get_history():
    student_id = request.args.get("student_id")
    return jsonify(load_history(student_id))