import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
import tracker  # noqa: E402


def test_formula_text_is_neutralised():
    assert tracker.safe("=HYPERLINK(\"http://x\")") == "'=HYPERLINK(\"http://x\")"
    assert tracker.safe("@SUM(1)").startswith("'")
    assert tracker.safe("Backend Engineer") == "Backend Engineer"
    assert tracker.safe(5) == 5


def test_only_http_links():
    assert tracker.safe_url("https://jobs.lever.co/a/b") == "https://jobs.lever.co/a/b"
    with pytest.raises(ValueError):
        tracker.safe_url("javascript:alert(1)")
