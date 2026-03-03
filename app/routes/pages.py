from flask import Blueprint, render_template, request

from app.services.student_service      import load_all as load_students
from app.generators.content_generator  import load_history
from app.prompts.prompt_builder        import CONTENT_TYPE_LABELS
from app.utils.api_client              import cache_stats

pages = Blueprint("pages", __name__)


# Página principal — carrega alunos e estatísticas de cache para o formulário
@pages.route("/")
def index():
    return render_template(
        "index.html",
        students     = load_students(),
        content_types= [{"key": k, "label": v} for k, v in CONTENT_TYPE_LABELS.items()],
        cache_stats  = cache_stats(),
    )


# Página de histórico — filtra gerações por aluno se o parâmetro for informado
@pages.route("/history")
def history():
    student_id = request.args.get("student_id")
    return render_template(
        "history.html",
        records          = load_history(student_id or None),
        students         = load_students(),
        selected_student = student_id,
    )