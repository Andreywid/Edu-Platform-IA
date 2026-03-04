
from app.generators.content_generator  import (
    generate_content,
    generate_full_material,
    compare_prompt_versions,
    load_history,
)
from app.prompts.prompt_builder   import CONTENT_TYPE_LABELS
from app.services.student_service import load_all as load_students
from app.utils.api_client         import cache_stats, clear_cache

DIVIDER      = "-" * 60
DIVIDER_BOLD = "=" * 60


# ── Exibição ───────────────────────────────────

# Imprime o cabecalho da aplicacao com informacoes de cache
def print_header() -> None:
    stats = cache_stats()
    print("\n" + DIVIDER_BOLD)
    print("  EduPlatform IA -- Materiais Educativos com IA")
    print(f"  Cache: {stats['entries']} entradas ({stats['size_kb']} KB)")
    print(DIVIDER_BOLD)


# Exibe um menu numerado e retorna a escolha digitada pelo usuario
def print_menu(title: str, options: list[tuple]) -> str:
    print(f"\n{title}")
    for key, label in options:
        print(f"  [{key}] {label}")
    return input("\n> ").strip().lower()


# ── Selecao interativa ─────────────────────────

# Lista os alunos cadastrados e retorna o perfil selecionado
def pick_student() -> dict | None:
    students = load_students()
    print("\nAlunos disponíveis:")
    for i, s in enumerate(students, 1):
        print(f"  [{i}] {s['name']} | {s['age']} anos | {s['knowledge_level']} | {s['learning_style']}")
    try:
        idx = int(input("\n> Numero do aluno: ")) - 1
        if 0 <= idx < len(students):
            return students[idx]
    except ValueError:
        pass
    print("  Opcao invalida.")
    return None


# Lista os tipos de conteudo e retorna a chave do tipo selecionado
def pick_content_type() -> str | None:
    options = list(CONTENT_TYPE_LABELS.items())
    print("\nTipo de conteudo:")
    for i, (key, label) in enumerate(options, 1):
        print(f"  [{i}] {label}")
    try:
        idx = int(input("\n> Numero: ")) - 1
        if 0 <= idx < len(options):
            return options[idx][0]
    except ValueError:
        pass
    print("  Opcao invalida.")
    return None


# Pergunta ao usuario qual versao de prompt usar e retorna "v1" ou "v2"
def pick_version() -> str:
    print("\nVersao do prompt:")
    print("  [1] v1 -- Base (chain-of-thought simples)")
    print("  [2] v2 -- Avancada (few-shot + raciocinio explicito)")
    choice = input("\n> Escolha [1/2]: ").strip()
    return "v2" if choice == "2" else "v1"


# ── Acoes do menu ──────────────────────────────

# Gera um unico tipo de conteudo para o aluno e topico escolhidos
def action_generate_one() -> None:
    student = pick_student()
    if not student:
        return

    topic = input("\n> Topico a ensinar: ").strip()
    if not topic:
        print("  Topico vazio.")
        return

    content_type = pick_content_type()
    if not content_type:
        return

    version = pick_version()
    result  = generate_content(student, topic, content_type, version)

    print("\n" + DIVIDER)
    print(result["generated_content"])
    print(DIVIDER)
    print(f"  Tokens: {result['tokens_used']['total']} | Cache: {result['cached']}")


# Gera os 4 tipos de conteudo e exibe um preview de cada um
def action_generate_all() -> None:
    student = pick_student()
    if not student:
        return

    topic = input("\n> Topico a ensinar: ").strip()
    if not topic:
        print("  Topico vazio.")
        return

    version  = pick_version()
    document = generate_full_material(student, topic, version)

    print("\nMaterial completo gerado.")
    for c in document["contents"]:
        preview = c["generated_content"]
        print(f"\n{DIVIDER}")
        print(f"  {c['content_type_label'].upper()}")
        print(DIVIDER)
        print(preview[:500] + ("..." if len(preview) > 500 else ""))


# Gera o mesmo conteudo em v1 e v2 e exibe as metricas comparativas
def action_compare() -> None:
    student = pick_student()
    if not student:
        return

    topic = input("\n> Topico: ").strip()
    if not topic:
        return

    content_type = pick_content_type()
    if not content_type:
        return

    result = compare_prompt_versions(student, topic, content_type)
    m      = result["comparison_metrics"]

    print(f"\n{DIVIDER}")
    print(f"  Comparacao -- {CONTENT_TYPE_LABELS[content_type]}")
    print(DIVIDER)
    print(f"\n  v1 Base     -> {m['v1_response_length']} chars | {m['v1_tokens']} tokens")
    print(f"  v2 Avancada -> {m['v2_response_length']} chars | {m['v2_tokens']} tokens")
    print(f"\n  Arquivo salvo: {result['_saved_to']}")


# Exibe o historico de todos os materiais gerados
def action_history() -> None:
    records = load_history()
    if not records:
        print("\n  Nenhum material gerado ainda.")
        return

    print(f"\nHistorico ({len(records)} registros):\n")
    for r in records:
        print(
            f"  {r['generated_at']}  |  {r['student']:<18}  |"
            f"  {r['topic']:<25}  |  {r['version']}  |  {r['total_tokens']} tokens"
        )


# Exibe estatisticas do cache e oferece opcao de limpeza
def action_cache() -> None:
    stats = cache_stats()
    print(f"\n  Cache: {stats['entries']} entradas | {stats['size_kb']} KB")
    if input("  Limpar cache? [s/N]: ").strip().lower() == "s":
        removed = clear_cache()
        print(f"  {removed} entradas removidas.")


# ── Entry point ────────────────────────────────

# Loop principal -- exibe menu e despacha para a acao escolhida
def main() -> None:
    print_header()

    actions = {
        "1": action_generate_one,
        "2": action_generate_all,
        "3": action_compare,
        "4": action_history,
        "5": action_cache,
    }

    while True:
        choice = print_menu("Menu principal", [
            ("1", "Gerar um tipo de conteudo"),
            ("2", "Gerar material completo (4 tipos)"),
            ("3", "Comparar versoes de prompt (v1 vs v2)"),
            ("4", "Ver historico"),
            ("5", "Gerenciar cache"),
            ("0", "Sair"),
        ])

        if choice == "0":
            print("\n  Ate logo.\n")
            break
        elif choice in actions:
            actions[choice]()
        else:
            print("  Opcao invalida.")


if __name__ == "__main__":
    main()