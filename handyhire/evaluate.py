"""Measure go/skip decisions against labelled roles.

    handyhire eval examples/labelled_roles.json --profile profile.example.toml

Each role carries "label": "go" or "skip". Prints accuracy, precision and recall of "go", and every
miss, so a rule change shows at once whether it helped. Use your own past decisions (roles you applied
to vs skipped) as the labelled file for a real benchmark; the example file is a smoke test.
"""
from .profile import Profile
from .score import score


def evaluate(roles: list[dict], profile: Profile) -> dict:
    tp = fp = fn = tn = 0
    misses = []
    for r in roles:
        want = r["label"] == "go"
        v = score(r, profile)
        tp += want and v.go
        fp += (not want) and v.go
        fn += want and not v.go
        tn += (not want) and not v.go
        if want != v.go:
            misses.append(f"{r['label']:>4} but scored {'go' if v.go else 'skip'} (fit {v.fit}): "
                          f"{r.get('title')} [{r.get('country')}] - {'; '.join(v.reasons)}")
    n = len(roles) or 1
    return {
        "roles": len(roles),
        "accuracy": round((tp + tn) / n, 3),
        "precision": round(tp / (tp + fp), 3) if tp + fp else None,
        "recall": round(tp / (tp + fn), 3) if tp + fn else None,
        "misses": misses,
    }
