import json
from pathlib import Path

from handyhire.evaluate import evaluate
from handyhire.profile import load

ROOT = Path(__file__).parent.parent


def test_labelled_examples_do_not_regress():
    roles = json.loads((ROOT / "examples/labelled_roles.json").read_text())
    result = evaluate(roles, load(ROOT / "profile.example.toml"))
    assert result["accuracy"] >= 0.9, result["misses"]
