import json
from pathlib import Path

PROFILES_PATH = Path(__file__).parent.parent.parent / "data" / "profiles" / "students.json"

VALID_LEVELS = {"iniciante", "intermediário", "avançado"}
VALID_STYLES = {"visual", "auditivo", "leitura-escrita", "cinestésico"}


# Lê e retorna todos os perfis de alunos do arquivo JSON
def load_all() -> list[dict]:
    with open(PROFILES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# Busca um aluno pelo ID; retorna None se não encontrado
def find_by_id(student_id: str) -> dict | None:
    return next((s for s in load_all() if s["id"] == student_id), None)


# Valida os campos do novo aluno; retorna mensagem de erro ou None se válido
def validate(data: dict) -> str | None:
    if not data.get("name", "").strip():
        return "Campo 'name' é obrigatório."
    if not str(data.get("age", "")).isdigit():
        return "Campo 'age' deve ser um número inteiro."
    if not (5 <= int(data["age"]) <= 100):
        return "Idade deve estar entre 5 e 100."
    if data.get("knowledge_level") not in VALID_LEVELS:
        return f"Campo 'knowledge_level' deve ser um de: {VALID_LEVELS}"
    if data.get("learning_style") not in VALID_STYLES:
        return f"Campo 'learning_style' deve ser um de: {VALID_STYLES}"
    return None


# Cria e persiste um novo perfil de aluno; retorna o objeto criado
def add(data: dict) -> dict:
    students = load_all()

    new_student = {
        "id":              f"student_{str(len(students) + 1).zfill(3)}",
        "name":            data["name"].strip(),
        "age":             int(data["age"]),
        "knowledge_level": data["knowledge_level"],
        "learning_style":  data["learning_style"],
        "interests":       [i.strip() for i in data.get("interests", "").split(",") if i.strip()],
    }

    students.append(new_student)
    with open(PROFILES_PATH, "w", encoding="utf-8") as f:
        json.dump(students, f, ensure_ascii=False, indent=2)

    return new_student