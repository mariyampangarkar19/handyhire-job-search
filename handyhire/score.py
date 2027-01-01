"""Go or skip: a rule-based first pass that is cheap, explainable and the same every run.

An LLM can refine the shortlist afterwards, but hard rules (title level, years asked, the right to
work, the main language) are decided here so a model can never talk a bad fit back in.
"""
import re
from dataclasses import dataclass, field

from .profile import Profile

NO_SPONSOR = [
    r"no (visa )?sponsorship", r"not (able|in a position) to (offer|provide) (visa )?sponsorship",
    r"unable to sponsor", r"(must|need to) (already )?have (the )?(right|authori[sz]ation) to work",
    r"eu citizens? only", r"(eu|eea) (work )?(permit|passport) (is )?required",
    r"without (the need for )?(visa )?sponsorship",
]
SPONSOR = [r"visa sponsorship (is )?(available|provided|offered)", r"we (can|will|do) sponsor",
           r"relocation (support|package|assistance)", r"blue card", r"we sponsor visas"]
# "3+ years of experience", "3-5 yrs experience", "experience: 4 years", "minimum of 5 years". A bare
# "10 years" (company age, benefits) is ignored, so it can't skip a good role by accident.
YEARS = re.compile(
    r"(\d{1,2})\s*\+?\s*(?:-|to)?\s*(?:\d{1,2}\s*\+?\s*)?(?:years?|yrs?)\s*(?:of\s+)?(?:\w+\s+){0,3}?(?:experience|exp\b)"
    r"|experience[^.\d]{0,30}?(\d{1,2})\s*\+?\s*(?:years?|yrs?)"
    r"|(?:minimum|at least|min\.?)\s+(?:of\s+)?(\d{1,2})\s*\+?\s*(?:years?|yrs?)", re.I)


@dataclass
class Verdict:
    go: bool
    fit: int  # 1-5
    reasons: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)


def _has(patterns, text):
    return any(re.search(p, text) for p in patterns)


def _words(text):
    return f" {re.sub(r'[^a-z0-9+#./ ]', ' ', text.lower())} "


def years_asked(text: str) -> int | None:
    found = [int(next(g for g in m.groups() if g)) for m in YEARS.finditer(text or "")]
    found = [y for y in found if y <= 20]
    return min(found) if found else None


def score(role: dict, profile: Profile) -> Verdict:
    title = (role.get("title") or "").lower()
    body = " ".join(str(role.get(k) or "") for k in ("description", "key_skills", "sponsorship")).lower()
    reasons: list[str] = []

    # Hard skips
    for w in profile.skip_title_words:
        if re.search(rf"(^|\W){re.escape(w)}(\W|$)", title):
            return Verdict(False, 1, [f"title is {w!r} level"])
    market = profile.market(role.get("country", ""))
    if market is None:
        return Verdict(False, 1, [f"{role.get('country') or 'unknown country'} is not one of your markets"])
    asked = role.get("years_required")
    if asked and re.match(r"\s*\d", str(asked)):
        asked = int(re.match(r"\s*(\d+)", str(asked)).group(1))
    else:
        asked = years_asked(body)
    if asked is not None and asked >= max(5, profile.years_experience + 2):
        return Verdict(False, 1, [f"asks for {asked}+ years"])
    if not market.right_to_work and _has(NO_SPONSOR, body):
        return Verdict(False, 1, ["needs the right to work, which you don't have there yet"])
    main_lang = _words(" ".join([title, str(role.get("key_skills") or "").split(",")[0]]))
    for lang in profile.skip_languages:
        if f" {lang} " in main_lang:
            return Verdict(False, 2, [f"main language is {lang}"])

    # Soft score
    wanted = [s.strip().lower() for s in str(role.get("key_skills") or "").split(",") if s.strip()]
    text = _words(body)
    if wanted:
        have = [s for s in wanted if s in profile.skills]
        missing = [s for s in wanted if s not in profile.skills]
        overlap = len(have) / len(wanted)
    else:
        have = [s for s in profile.skills if f" {s} " in text]
        missing = []
        overlap = min(1.0, len(have) / 6)
    # Postings list wish-lists, so 60% overlap already counts as a full skills match.
    fit = 1 + round(min(1.0, overlap / 0.6) * 3)  # 1-4 from skills
    if any(t in title.replace("-", " ") for t in profile.target_titles):
        fit += 1
        reasons.append("title is one you target")
    reasons.append(f"{len(have)} of your skills match" + (f" ({', '.join(sorted(have)[:5])})" if have else ""))
    if asked is not None:
        reasons.append(f"asks for {asked}+ years")
    if not market.right_to_work and _has(SPONSOR, body):
        reasons.append("offers sponsorship or relocation")
        fit += 1
    fit = max(1, min(5, fit))
    return Verdict(fit >= 4, fit, reasons, missing)
