import hashlib
import json

from src.cache.redis_client import get_redis


def _build_cache_key(
    model: str,
    prompt_hash: str,
    resume_hash: str,
    job_content_hash: str,
) -> str:
    return (
        f"ai:job_match:v1:{model}:{prompt_hash}:{resume_hash}:{job_content_hash}"
    )


def _hash_content(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def get_cached_match(
    *,
    model: str,
    prompt: str,
    resume_text: str,
    job_jd: str,
    job_requirements: str,
    job_tech_stack: str,
) -> dict | None:
    r = get_redis()
    if r is None:
        return None

    key = _build_cache_key(
        model=model,
        prompt_hash=_hash_content(prompt),
        resume_hash=_hash_content(resume_text),
        job_content_hash=_hash_content(
            job_jd + job_requirements + job_tech_stack
        ),
    )
    try:
        cached = r.get(key)
        if cached:
            return json.loads(cached)
    except Exception:
        pass
    return None


def set_cached_match(
    *,
    model: str,
    prompt: str,
    resume_text: str,
    job_jd: str,
    job_requirements: str,
    job_tech_stack: str,
    result: dict,
    ttl: int = 86400,
) -> None:
    r = get_redis()
    if r is None:
        return

    key = _build_cache_key(
        model=model,
        prompt_hash=_hash_content(prompt),
        resume_hash=_hash_content(resume_text),
        job_content_hash=_hash_content(
            job_jd + job_requirements + job_tech_stack
        ),
    )
    try:
        r.setex(key, ttl, json.dumps(result, ensure_ascii=False))
    except Exception:
        pass
