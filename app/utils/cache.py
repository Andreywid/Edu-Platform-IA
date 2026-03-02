import json
import hashlib
from pathlib import Path

# Diretório onde os arquivos de cache são salvos
CACHE_DIR = Path(__file__).parent.parent.parent / "data" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


# Gera uma chave única e determinística a partir do conteúdo do prompt
def make_cache_key(prompt: str) -> str:
    return hashlib.md5(prompt.encode()).hexdigest()


# Tenta recuperar uma resposta previamente salva; retorna None se não existir
def load(prompt: str) -> dict | None:
    key = make_cache_key(prompt)
    cache_file = CACHE_DIR / f"{key}.json"

    if not cache_file.exists():
        return None

    with open(cache_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"  [CACHE HIT] chave={key[:8]}...")
    return data


# Persiste a resposta da API em disco para reutilização futura
def save(prompt: str, response_data: dict) -> None:
    key = make_cache_key(prompt)
    cache_file = CACHE_DIR / f"{key}.json"

    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(response_data, f, ensure_ascii=False, indent=2)

    print(f"  [CACHE SAVE] chave={key[:8]}...")


# Remove todos os arquivos de cache e retorna a quantidade deletada
def clear() -> int:
    removed = 0
    for cache_file in CACHE_DIR.glob("*.json"):
        cache_file.unlink()
        removed += 1
    return removed


# Retorna métricas sobre o estado atual do cache (entradas e tamanho em KB)
def stats() -> dict:
    files = list(CACHE_DIR.glob("*.json"))
    total_size = sum(f.stat().st_size for f in files)
    return {
        "entries": len(files),
        "size_kb": round(total_size / 1024, 2),
    }