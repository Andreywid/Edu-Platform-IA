import os
import time

from groq import Groq
from dotenv import load_dotenv

from app.utils import cache as prompt_cache

load_dotenv()

# Modelo e limite de tokens configurados centralmente
MODEL      = "llama-3.1-8b-instant"
MAX_TOKENS = 1500


# Inicializa e retorna o cliente Groq autenticado com a chave do .env
def _get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "Chave GROQ_API_KEY não encontrada. "
            "Adicione-a no arquivo .env"
        )
    return Groq(api_key=api_key)


# Monta o payload de resposta padronizado a partir do retorno da API
def _build_response(api_response, elapsed: float) -> dict:
    return {
        "content": api_response.choices[0].message.content,
        "tokens_used": {
            "input":  api_response.usage.prompt_tokens,
            "output": api_response.usage.completion_tokens,
            "total":  api_response.usage.total_tokens,
        },
        "model":           MODEL,
        "elapsed_seconds": elapsed,
        "timestamp":       time.strftime("%Y-%m-%dT%H:%M:%S"),
        "cached":          False,
    }


# Envia o prompt à API Groq e retorna a resposta estruturada
def _call_api(prompt: str) -> dict:
    client = _get_client()
    print(f"  [API CALL] modelo={MODEL}")

    start = time.time()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=MAX_TOKENS,
        temperature=0.7,
    )
    elapsed = round(time.time() - start, 2)

    data = _build_response(response, elapsed)
    print(f"  [API OK] tokens={data['tokens_used']['total']} | tempo={elapsed}s")
    return data


# Ponto de entrada principal: verifica cache antes de chamar a API
def generate(prompt: str, use_cache: bool = True) -> dict:
    if use_cache:
        cached = prompt_cache.load(prompt)
        if cached:
            cached["cached"] = True
            return cached

    try:
        response_data = _call_api(prompt)
    except Exception as e:
        raise RuntimeError(f"Erro na API Groq: {e}")

    if use_cache:
        prompt_cache.save(prompt, response_data)

    return response_data


# Expõe as funções de cache para uso externo
def clear_cache() -> int:
    return prompt_cache.clear()


def cache_stats() -> dict:
    return prompt_cache.stats()