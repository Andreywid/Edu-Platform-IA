import pytest
from app.utils import cache

PROMPT        = "prompt de teste para o cache"
PROMPT_OUTRO  = "outro prompt diferente"

RESPONSE = {
    "content":         "Resposta de teste",
    "tokens_used":     {"input": 10, "output": 20, "total": 30},
    "model":           "test-model",
    "elapsed_seconds": 1.0,
    "timestamp":       "2025-01-01T00:00:00",
    "cached":          False,
}


# ── make_cache_key ─────────────────────────────

def test_cache_key_retorna_string_md5():
    key = cache.make_cache_key(PROMPT)
    assert isinstance(key, str)
    assert len(key) == 32  # MD5 sempre tem 32 caracteres hex


def test_cache_key_e_deterministico():
    # mesma entrada deve sempre gerar a mesma chave
    assert cache.make_cache_key(PROMPT) == cache.make_cache_key(PROMPT)


def test_cache_key_e_unico_por_prompt():
    # prompts diferentes devem gerar chaves diferentes
    assert cache.make_cache_key(PROMPT) != cache.make_cache_key(PROMPT_OUTRO)


# ── save / load ────────────────────────────────

def test_save_e_load_retornam_mesmos_dados():
    cache.clear()
    cache.save(PROMPT, RESPONSE)

    resultado = cache.load(PROMPT)

    assert resultado is not None
    assert resultado["content"]                  == RESPONSE["content"]
    assert resultado["tokens_used"]["total"]     == 30
    assert resultado["model"]                    == "test-model"


def test_load_retorna_none_para_prompt_inexistente():
    cache.clear()
    assert cache.load("prompt que nunca existiu") is None


def test_load_nao_confunde_prompts_diferentes():
    cache.clear()
    cache.save(PROMPT, RESPONSE)

    # salva outro prompt com conteúdo diferente
    outro_response = {**RESPONSE, "content": "outra resposta"}
    cache.save(PROMPT_OUTRO, outro_response)

    assert cache.load(PROMPT)["content"]       == "Resposta de teste"
    assert cache.load(PROMPT_OUTRO)["content"] == "outra resposta"


# ── clear ──────────────────────────────────────

def test_clear_remove_todos_os_arquivos():
    cache.save(PROMPT, RESPONSE)
    cache.save(PROMPT_OUTRO, RESPONSE)

    removed = cache.clear()

    assert removed >= 2
    assert cache.load(PROMPT)       is None
    assert cache.load(PROMPT_OUTRO) is None


def test_clear_em_cache_vazio_retorna_zero():
    cache.clear()
    assert cache.clear() == 0


# ── stats ──────────────────────────────────────

def test_stats_em_cache_vazio():
    cache.clear()
    stats = cache.stats()
    assert stats["entries"] == 0
    assert stats["size_kb"] == 0.0


def test_stats_refletem_entradas_salvas():
    cache.clear()
    cache.save(PROMPT, RESPONSE)
    cache.save(PROMPT_OUTRO, RESPONSE)

    stats = cache.stats()
    assert stats["entries"] == 2
    assert stats["size_kb"] > 0