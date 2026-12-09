"""Check if a PDF is a resume. Job descriptions and other documents fail the check.
This runs on the computer. It costs no tokens."""
import re

MIN_CHARS = 250
MAX_CHARS = 18000

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"\+?\d[\d\s().-]{8,}\d")
LINK = re.compile(r"linkedin\.com|github\.com", re.I)
DATE_RANGE = re.compile(
    r"(?:19|20)\d{2}\s*(?:-|\u2013|\u2014|to)\s*(?:(?:19|20)\d{2}|present|current|now)", re.I
)

# Headings that most resumes have.
SECTIONS = {
    "experience", "work experience", "professional experience", "employment history",
    "work history", "education", "skills", "technical skills", "key skills", "projects",
    "summary", "professional summary", "profile", "objective", "career objective",
    "certifications", "achievements", "internships", "languages", "references",
}

# Phrases that job descriptions have, but resumes do not.
JOB_PHRASES = [
    "we are looking for", "we are hiring", "job description", "about the company",
    "about us", "about the role", "what you will do", "what we offer", "benefits",
    "apply now", "how to apply", "equal opportunity", "must have", "nice to have",
    "the ideal candidate", "job summary", "key responsibilities", "you will be",
    "preferred qualifications", "salary range", "we offer", "join our team",
]


def _count_sections(text: str) -> int:
    found = set()
    for line in text.splitlines():
        head = re.sub(r"[^a-z ]", "", line.lower()).strip()
        if head in SECTIONS and len(line) < 40:
            found.add(head)
    return len(found)


def _words(text: str) -> set:
    return set(re.findall(r"[a-z]{3,}", text.lower()))


def _overlap(a: str, b: str) -> float:
    wa, wb = _words(a), _words(b)
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def check_resume(text: str, jd_text: str = ""):
    """Return (True, "") for a resume. Return (False, reason) for all other files.
    Reasons: short, long, same_as_job, job, other."""
    body = text.strip()
    low = body.lower()

    if len(body) < MIN_CHARS:
        return False, "short"
    if len(body) > MAX_CHARS:
        return False, "long"
    if jd_text.strip() and _overlap(body, jd_text) > 0.8:
        return False, "same_as_job"

    contact = sum([bool(EMAIL.search(body)), bool(PHONE.search(body)), bool(LINK.search(body))])
    has_dates = bool(DATE_RANGE.search(body))
    resume_points = _count_sections(body) * 2 + contact * 2 + (1 if has_dates else 0)
    job_hits = sum(1 for p in JOB_PHRASES if p in low)

    if job_hits >= 3 and job_hits * 2 > resume_points:
        return False, "job"
    if resume_points < 4:
        return False, "other"
    return True, ""
