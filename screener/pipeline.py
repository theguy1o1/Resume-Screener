"""The screening steps. Local checks run first. The AI adds a second view."""
from . import ai_client, config
from .experience import estimate_years, years_needed
from .similarity import similarity_scores
from .skills import find_skills_in_text, has_skill


def get_requirements(title: str, jd_text: str, use_ai: bool):
    """Return (requirements, warning). Use the AI when it is on. Else use local rules."""
    local = {"skills": find_skills_in_text(jd_text), "min_years": years_needed(jd_text)}
    if not use_ai:
        return local, None
    data, err = ai_client.read_job(title, jd_text)
    if data and data["skills"]:
        # If the AI gives no years, keep the local number.
        data["min_years"] = data["min_years"] or local["min_years"]
        return data, None
    return local, err


def verdict_for(score: int) -> str:
    if score >= config.STRONG_MATCH:
        return "strong"
    if score >= config.POSSIBLE_MATCH:
        return "possible"
    return "weak"


def combine(skills_part, exp_part, text_part, ai_part):
    weights = config.WEIGHTS_WITH_AI if ai_part is not None else config.WEIGHTS_NO_AI
    total = (
        weights["skills"] * skills_part
        + weights["experience"] * exp_part
        + weights["text"] * text_part
        + weights["ai"] * (ai_part or 0.0)
    )
    return int(round(total * 100))


def screen(title, jd_text, resumes: dict, use_ai: bool, on_progress=None):
    """resumes maps a name to its text. Returns (requirements, results, warnings)."""
    warnings = []
    req, warn = get_requirements(title, jd_text, use_ai)
    if warn:
        warnings.append(warn)

    names = list(resumes)
    sims = similarity_scores(jd_text, [resumes[n] for n in names])

    results = []
    for i, name in enumerate(names):
        if on_progress:
            on_progress(i, len(names), name)
        text = resumes[name]
        low = text.lower()

        local_hits = {s for s in req["skills"] if has_skill(s, low)}
        ai = None
        if use_ai and req["skills"]:
            ai, err = ai_client.review_resume(text, req["skills"], req["min_years"])
            if err:
                warnings.append(err)

        hits = set(local_hits)
        if ai:
            hits |= set(ai["matched"])
        found = [s for s in req["skills"] if s in hits]
        missing = [s for s in req["skills"] if s not in hits]

        years = estimate_years(text)
        if ai and ai["years"] is not None:
            years = ai["years"]

        text_part = sims[i]
        skills_part = len(found) / len(req["skills"]) if req["skills"] else text_part
        exp_part = min(1.0, years / req["min_years"]) if req["min_years"] else 1.0
        ai_part = ai["fit"] if ai else None

        score = combine(skills_part, exp_part, text_part, ai_part)
        results.append({
            "name": name,
            "score": score,
            "verdict": verdict_for(score),
            "found": found,
            "missing": missing,
            "years": years,
            "note": ai["note"] if ai else "",
            "parts": {
                "skills": int(round(skills_part * 100)),
                "experience": int(round(exp_part * 100)),
                "text": int(round(text_part * 100)),
                "ai": None if ai_part is None else int(round(ai_part * 100)),
            },
            "ai_used": ai is not None,
        })

    results.sort(key=lambda r: r["score"], reverse=True)
    failed = use_ai and any(not r["ai_used"] for r in results) and req["skills"]
    if failed:
        warnings.append("ai_failed")
    return req, results, warnings
