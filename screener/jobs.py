"""Save, load and delete job descriptions as small JSON files."""
import json
import re

from . import config


def _slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "job"


def list_jobs() -> list:
    config.JOBS_DIR.mkdir(exist_ok=True)
    titles = []
    for path in sorted(config.JOBS_DIR.glob("*.json")):
        try:
            titles.append(json.loads(path.read_text(encoding="utf-8"))["title"])
        except (ValueError, KeyError):
            continue
    return titles


def load_job(title: str) -> dict:
    path = config.JOBS_DIR / f"{_slug(title)}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def save_job(title: str, text: str) -> None:
    config.JOBS_DIR.mkdir(exist_ok=True)
    path = config.JOBS_DIR / f"{_slug(title)}.json"
    path.write_text(json.dumps({"title": title, "text": text}, indent=2), encoding="utf-8")


def delete_job(title: str) -> None:
    path = config.JOBS_DIR / f"{_slug(title)}.json"
    if path.exists():
        path.unlink()
