"""Load the profile (profile.toml) that drives scoring."""
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Market:
    right_to_work: bool = False


@dataclass
class Profile:
    name: str = ""
    years_experience: float = 0
    skills: set[str] = field(default_factory=set)
    target_titles: list[str] = field(default_factory=list)
    skip_title_words: list[str] = field(default_factory=list)
    skip_languages: list[str] = field(default_factory=list)
    markets: dict[str, Market] = field(default_factory=dict)

    def market(self, country: str) -> Market | None:
        for name, m in self.markets.items():
            if name.lower() == (country or "").strip().lower():
                return m
        return None


def load(path: str | Path) -> Profile:
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    return Profile(
        name=data.get("name", ""),
        years_experience=float(data.get("years_experience", 0)),
        skills={s.lower().strip() for s in data.get("skills", [])},
        target_titles=[t.lower() for t in data.get("target_titles", [])],
        skip_title_words=[w.lower() for w in data.get("skip_title_words", [])],
        skip_languages=[w.lower() for w in data.get("skip_languages", [])],
        markets={k: Market(**v) for k, v in data.get("markets", {}).items()},
    )
