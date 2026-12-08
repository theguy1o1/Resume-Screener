"""Groq API calls. The prompts are short to save tokens. Answers are cached on disk."""
import hashlib
import json
import re
import time

import requests

from . import config

_last_call = 0.0


def available() -> bool:
    return bool(config.GROQ_API_KEY)


def _cache_path(key: str):
    config.CACHE_DIR.mkdir(exist_ok=True)
    return config.CACHE_DIR / (hashlib.sha256(key.encode("utf-8")).hexdigest() + ".json")


def _call(system: str, user: str, max_tokens: int):
    """Return (data, error). Retry when the rate limit stops a call."""
    global _last_call
    key = config.GROQ_MODEL + "|" + system + "|" + user
    path = _cache_path(key)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8")), None

    headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}"}
    body = {
        "model": config.GROQ_MODEL,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "temperature": 0,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }
    error = "Unknown error."
    for attempt in range(4):
        wait = config.PAUSE_SECONDS - (time.time() - _last_call)
        if wait > 0:
            time.sleep(wait)
        try:
            resp = requests.post(config.GROQ_URL, headers=headers, json=body, timeout=40)
            _last_call = time.time()
            if resp.status_code == 429:
                delay = float(resp.headers.get("retry-after", 2 * (attempt + 1)))
                time.sleep(min(delay, 20))
                error = "Rate limit reached."
                continue
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            data = json.loads(content)
            path.write_text(json.dumps(data), encoding="utf-8")
            return data, None
        except (requests.RequestException, KeyError, ValueError) as exc:
            error = str(exc)[:120]
            time.sleep(1)
    return None, error


def _trim(text: str, limit: int) -> str:
    """Cut long text. Keep the start, where most resumes list the key facts."""
    return text[:limit]


def read_job(title: str, jd_text: str):
    """Ask the AI for the skills and years in a job description. One call per job."""
    system = "Extract hiring needs. Reply with JSON only."
    user = (
        f"Title: {title}\nJob description:\n{_trim(jd_text, config.MAX_JD_CHARS)}\n"
        'JSON: {"skills":["max 15 short skill names"],"min_years":0}'
    )
    data, err = _call(system, user, config.MAX_JD_OUTPUT_TOKENS)
    if not data:
        return None, err
    skills = [str(s).strip() for s in data.get("skills", []) if str(s).strip()][:15]
    try:
        years = int(float(data.get("min_years", 0)))
    except (TypeError, ValueError):
        years = 0
    return {"skills": skills, "min_years": max(0, min(years, 40))}, None


def review_resume(resume_text: str, skills: list, min_years: int):
    """Ask the AI to compare one resume with the needed skills. One call per resume."""
    system = "You screen resumes. Reply with JSON only."
    user = (
        f"Needed skills: {', '.join(skills)}\nNeeded years: {min_years}\n"
        f"Resume:\n{_trim(resume_text, config.MAX_RESUME_CHARS)}\n"
        'JSON: {"matched":["needed skills the resume shows"],"years":0,'
        '"fit":0,"note":"max 20 words"}'
    )
    data, err = _call(system, user, config.MAX_OUTPUT_TOKENS)
    if not data:
        return None, err
    allowed = {s.lower(): s for s in skills}
    matched = []
    for s in data.get("matched", []):
        canon = allowed.get(str(s).lower().strip())
        if canon and canon not in matched:
            matched.append(canon)
    try:
        fit = max(0.0, min(100.0, float(data.get("fit", 0)))) / 100.0
    except (TypeError, ValueError):
        fit = 0.0
    try:
        years = max(0.0, min(40.0, float(data.get("years", 0))))
    except (TypeError, ValueError):
        years = None
    note = re.sub(r"\s+", " ", str(data.get("note", ""))).strip()[:160]
    return {"matched": matched, "fit": fit, "years": years, "note": note}, None
