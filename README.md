# EduPlatform IA

Gera materiais educativos personalizados com base no perfil de cada aluno —
nível de conhecimento, estilo de aprendizado (VARK), idade e interesses.

Usa engenharia de prompt com a API Groq (Llama 3.1). Tem interface web,
CLI e API REST.

---

## Instalação rápida

```bash
git clone https://github.com/Andreywid/edu-platform-ia.git
cd edu-platform-ia

python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# coloque sua GROQ_API_KEY no .env
# chave gratuita em https://console.groq.com
```

```bash
python app.py   # web em http://localhost:5000
python cli.py   # terminal
pytest tests/   # testes
```

---

## O que gera

Para cada aluno + tópico, o sistema produz 4 tipos de conteúdo:

- **Explicação Conceitual** — Chain-of-Thought, constrói o raciocínio em etapas
- **Exemplos Práticos** — conectados aos interesses do aluno
- **Perguntas de Reflexão** — nível cognitivo calibrado pela Taxonomia de Bloom
- **Resumo Visual** — mapa mental ASCII adaptado ao estilo VARK

Cada tipo tem v1 (base) e v2 (com few-shot). A interface compara as duas
com métricas de tokens e tamanho de resposta.

---

## API

```bash
# gerar material completo
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"student_id":"student_001","topic":"fotossíntese","version":"v2"}'

# comparar v1 vs v2
curl -X POST http://localhost:5000/api/compare \
  -H "Content-Type: application/json" \
  -d '{"student_id":"student_001","topic":"fotossíntese","content_type":"conceptual"}'
```

Endpoints disponíveis: `GET /`, `GET /history`, `POST /api/generate`,
`POST /api/compare`, `GET|POST /api/students`, `GET|DELETE /api/cache`,
`GET /api/history`.

---

## Estrutura

```
app/
├── routes/        # pages.py (HTML) e api.py (JSON)
├── prompts/       # persona, adapters VARK+Bloom, builders, factory
├── generators/    # orquestração e persistência
├── services/      # student_service (carregar, validar, criar)
└── utils/         # cache MD5 e cliente Groq

data/
├── profiles/students.json   # 5 perfis pré-configurados
└── samples/                 # exemplos reais de output
```

---

As decisões de engenharia de prompt estão em
[`PROMPT_ENGINEERING_NOTES.md`](./PROMPT_ENGINEERING_NOTES.md).