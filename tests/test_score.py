from pathlib import Path

from handyhire.profile import load
from handyhire.score import score, years_asked

PROFILE = load(Path(__file__).parent.parent / "profile.example.toml")


def role(**kw):
    base = {"country": "UAE", "title": "Backend Engineer", "key_skills": "Python, FastAPI, PostgreSQL, AWS"}
    return base | kw


def test_good_fit_is_go():
    v = score(role(), PROFILE)
    assert v.go and v.fit >= 4


def test_senior_title_is_skipped():
    v = score(role(title="Senior Backend Engineer"), PROFILE)
    assert not v.go and "senior" in v.reasons[0]


def test_too_many_years_is_skipped():
    assert not score(role(years_required="6+"), PROFILE).go


def test_unknown_market_is_skipped():
    assert not score(role(country="Brazil"), PROFILE).go


def test_no_sponsorship_skipped_only_without_right_to_work():
    text = "Applicants must already have the right to work in this country."
    assert not score(role(country="Germany", description=text), PROFILE).go
    assert score(role(country="UAE", description=text), PROFILE).go


def test_sponsorship_offer_boosts_fit():
    plain = score(role(country="Germany", key_skills="Python, Kafka, Spark"), PROFILE)
    boosted = score(role(country="Germany", key_skills="Python, Kafka, Spark",
                         description="Visa sponsorship is available and we offer a relocation package."), PROFILE)
    assert boosted.fit == plain.fit + 1


def test_main_language_skip():
    assert not score(role(title="Java Developer", key_skills="Java, Spring"), PROFILE).go


def test_missing_skills_listed():
    v = score(role(key_skills="Python, Terraform"), PROFILE)
    assert v.missing_skills == ["terraform"]


def test_years_asked():
    assert years_asked("3-5 years of experience") == 3
    assert years_asked("at least 4+ yrs") == 4
    assert years_asked("no number here") is None


def test_years_ignores_unrelated_numbers():
    assert years_asked("Founded 10 years ago, we offer 25 days of leave.") is None
    assert years_asked("5+ years of professional software experience") == 5
    assert years_asked("Experience: 4 years in backend roles") == 4
