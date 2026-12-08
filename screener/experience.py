"""Estimate years of experience from resume text."""
import re
from datetime import date

CLAIM_A = re.compile(r"(\d{1,2})\s*\+?\s*(?:years|yrs|year)[^.\n]{0,30}experience", re.I)
CLAIM_B = re.compile(r"experience[^.\n]{0,20}?(\d{1,2})\s*\+?\s*(?:years|yrs|year)", re.I)
RANGE = re.compile(
    r"((?:19|20)\d{2})\s*(?:-|\u2013|\u2014|to)\s*((?:19|20)\d{2}|present|current|now)", re.I
)
SECTION = re.compile(
    r"(?:work experience|professional experience|employment history|experience)"
    r"(.*?)(?:education|projects|skills|certifications|$)",
    re.I | re.S,
)
JD_YEARS = re.compile(r"(\d{1,2})\s*\+?\s*(?:years|yrs|year)", re.I)


def years_needed(jd_text: str) -> int:
    """Read the smallest years number in the job description."""
    nums = [int(n) for n in JD_YEARS.findall(jd_text) if 0 < int(n) <= 25]
    return min(nums) if nums else 0


def estimate_years(text: str) -> float:
    claims = [int(n) for n in CLAIM_A.findall(text) + CLAIM_B.findall(text)]
    claims = [c for c in claims if 0 < c <= 40]
    if claims:
        return float(max(claims))

    # Use only the experience section. This keeps school years out.
    section = text
    for match in SECTION.finditer(text):
        if len(match.group(1)) > 50:
            section = match.group(1)
            break

    this_year = date.today().year
    spans = []
    for start, end in RANGE.findall(section):
        s = int(start)
        e = this_year if end.lower() in ("present", "current", "now") else int(end)
        if 0 <= e - s <= 40:
            spans.append((s, e))
    if not spans:
        return 0.0

    spans.sort()
    total, cur_s, cur_e = 0, spans[0][0], spans[0][1]
    for s, e in spans[1:]:
        if s <= cur_e:
            cur_e = max(cur_e, e)
        else:
            total += cur_e - cur_s
            cur_s, cur_e = s, e
    total += cur_e - cur_s
    return float(total)
