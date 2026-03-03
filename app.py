"""
EduPlatform IA — Ponto de Entrada
-----------------------------------
Inicializa o app Flask e registra os blueprints de rotas.
Não contém lógica de negócio.
"""

from flask import Flask
from app.routes.pages import pages
from app.routes.api   import api

app = Flask(__name__, template_folder="templates", static_folder="static")

# Registra os dois grupos de rotas
app.register_blueprint(pages)
app.register_blueprint(api)

if __name__ == "__main__":
    app.run(debug=True, port=5000)