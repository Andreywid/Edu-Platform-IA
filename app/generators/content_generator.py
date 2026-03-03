import json
import time
from pathlib import Path

from app.prompts.prompt_builder import build_prompt, CONTENT_TYPE_LABELS, ContentType
from app.utils.api_client import generate as call_llm

# Diretório onde os materiais gerados são salvos
OUTPUT_DIR = Path(__file__).parent.parent.parent / "data" / "samples"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Lista ordenada dos 4 tipos de conteúdo suportados
CONTENT_TYPES: list[ContentType] = ["conceptual", "practical", "reflection", "visual_summary"]


# Gera nome de arquivo seguro combinando ID do aluno, tópico, versão e timestamp
def _build_filename(student: dict, topic: str, version: str) -> str:
    safe_topic = "".join(c for c in topic if c.isalnum() or c in " _-")[:30].strip().replace(" ", "_")
    timestamp  = time.strftime("%Y%m%d_%H%M%S")
    return f"{student['id']}_{safe_topic}_{version}_{timestamp}.json"


# Persiste um documento dict como arquivo JSON indentado no OUTPUT_DIR
def _save_json(filename: str, document: dict) -> Path:
    filepath = OUTPUT_DIR / filename
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(document, f, ensure_ascii=False, indent=2)
    return filepath


# Gera um único tipo de conteúdo para o aluno e tópico informados
def generate_content(
    student: dict,
    topic: str,
    content_type: ContentType,
    version: str = "v1",
    use_cache: bool = True,
) -> dict:
    print(f"\n→ [{CONTENT_TYPE_LABELS[content_type]}] | versão={version}")

    prompt       = build_prompt(student, topic, content_type, version)
    api_response = call_llm(prompt, use_cache=use_cache)

    return {
        "content_type":       content_type,
        "content_type_label": CONTENT_TYPE_LABELS[content_type],
        "prompt_version":     version,
        "prompt_used":        prompt,
        "generated_content":  api_response["content"],
        "tokens_used":        api_response["tokens_used"],
        "model":              api_response["model"],
        "elapsed_seconds":    api_response.get("elapsed_seconds"),
        "cached":             api_response.get("cached", False),
        "generated_at":       api_response["timestamp"],
    }


# Gera os 4 tipos de conteúdo em sequência e salva o material completo em JSON
def generate_full_material(
    student: dict,
    topic: str,
    version: str = "v1",
    use_cache: bool = True,
) -> dict:
    print(f"\n{'='*60}")
    print(f"  MATERIAL COMPLETO | aluno={student['name']} | tópico={topic} | versão={version}")
    print(f"{'='*60}")

    contents     = [generate_content(student, topic, ct, version, use_cache) for ct in CONTENT_TYPES]
    total_tokens = sum(c["tokens_used"]["total"] for c in contents)

    document = {
        "schema_version":   "1.0",
        "student":          student,
        "topic":            topic,
        "prompt_version":   version,
        "generated_at":     time.strftime("%Y-%m-%dT%H:%M:%S"),
        "total_tokens_used": total_tokens,
        "contents":         contents,
    }

    filepath = _save_json(_build_filename(student, topic, version), document)
    document["_saved_to"] = str(filepath)

    print(f"\n✅ Salvo em: {filepath} | tokens totais: {total_tokens}")
    return document


# Gera o mesmo conteúdo com v1 e v2 e salva um relatório comparativo em JSON
def compare_prompt_versions(
    student: dict,
    topic: str,
    content_type: ContentType,
) -> dict:
    print(f"\n{'='*60}")
    print(f"  COMPARAÇÃO v1 vs v2 | tipo={content_type} | aluno={student['name']}")
    print(f"{'='*60}")

    v1 = generate_content(student, topic, content_type, version="v1", use_cache=True)
    v2 = generate_content(student, topic, content_type, version="v2", use_cache=True)

    comparison = {
        "schema_version":     "1.0",
        "type":               "prompt_comparison",
        "student":            student,
        "topic":              topic,
        "content_type":       content_type,
        "content_type_label": CONTENT_TYPE_LABELS[content_type],
        "generated_at":       time.strftime("%Y-%m-%dT%H:%M:%S"),
        "v1":                 v1,
        "v2":                 v2,
        "comparison_metrics": {
            "v1_tokens":          v1["tokens_used"]["total"],
            "v2_tokens":          v2["tokens_used"]["total"],
            "v1_prompt_length":   len(v1["prompt_used"]),
            "v2_prompt_length":   len(v2["prompt_used"]),
            "v1_response_length": len(v1["generated_content"]),
            "v2_response_length": len(v2["generated_content"]),
        },
    }

    safe_topic = "".join(c for c in topic if c.isalnum() or c in " _-")[:30].strip().replace(" ", "_")
    filepath   = _save_json(f"compare_{student['id']}_{content_type}_{safe_topic}.json", comparison)
    comparison["_saved_to"] = str(filepath)

    print(f"\n✅ Comparação salva em: {filepath}")
    return comparison


# Lê os arquivos JSON salvos e retorna um resumo do histórico de gerações
def load_history(student_id: str | None = None) -> list[dict]:
    history = []

    for filepath in sorted(OUTPUT_DIR.glob("*.json")):
        if "compare_" in filepath.name:
            continue
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                doc = json.load(f)

            if student_id and doc.get("student", {}).get("id") != student_id:
                continue

            history.append({
                "file":         filepath.name,
                "student":      doc.get("student", {}).get("name"),
                "topic":        doc.get("topic"),
                "version":      doc.get("prompt_version"),
                "generated_at": doc.get("generated_at"),
                "total_tokens": doc.get("total_tokens_used"),
            })
        except (json.JSONDecodeError, KeyError):
            continue

    return history