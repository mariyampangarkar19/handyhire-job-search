"""Check that a posting is still open by asking the ATS's own API, not the HTML page.

Career pages often keep a closed job's URL alive (or redirect it to a search page), so a 200 on the
page proves nothing. The public job-board APIs answer the real question: is this job id still on
the board?

    python -m handyhire verify roles.json          # adds "live": true/false/null to each role
"""
import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import urlparse

TIMEOUT = 15
UA = "handyhire-verify/0.2 (+https://github.com/mariyampangarkar19/handyhire-job-search)"


@dataclass
class Check:
    live: bool | None  # None = could not tell (unsupported ATS or network error)
    ats: str
    detail: str
    title: str = ""


SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{1,100}$")
_board_cache: dict[str, dict] = {}  # Ashby returns a whole board; fetch it once per run


def parse(url: str) -> tuple[str, dict] | None:
    """Return (ats, ids) for a supported posting URL, or None. Ids are checked so a crafted link
    can only ever reach the ATS's own job API, never another path or host."""
    found = _parse(url)
    if found and all(SAFE_ID.match(str(v)) for k, v in found[1].items() if k != "eu"):
        return found
    return None


def _parse(url: str) -> tuple[str, dict] | None:
    u = urlparse(url)
    host, parts = u.netloc.lower(), [p for p in u.path.split("/") if p]
    if host == "greenhouse.io" or host.endswith(".greenhouse.io"):
        gh_jid = re.search(r"gh_jid=(\d+)", u.query)
        if "jobs" in parts:
            i = parts.index("jobs")
            if i >= 1 and i + 1 < len(parts) and parts[i + 1].isdigit():
                return "greenhouse", {"board": parts[i - 1], "job": parts[i + 1], "eu": ".eu." in host}
        if gh_jid and parts:
            return "greenhouse", {"board": parts[0], "job": gh_jid.group(1), "eu": ".eu." in host}
    if host in ("jobs.lever.co", "jobs.eu.lever.co") and len(parts) >= 2:
        return "lever", {"board": parts[0], "job": parts[1], "eu": ".eu." in host}
    if host == "jobs.ashbyhq.com" and len(parts) >= 2:
        return "ashby", {"board": parts[0], "job": parts[1]}
    return None


def api_urls(ats: str, ids: dict) -> list[str]:
    """Every API URL to try, in order. Greenhouse documents one host; EU boards also get the EU host first."""
    if ats == "greenhouse":
        hosts = (["boards-api.eu.greenhouse.io"] if ids["eu"] else []) + ["boards-api.greenhouse.io"]
        return [f"https://{h}/v1/boards/{ids['board']}/jobs/{ids['job']}" for h in hosts]
    return [api_url(ats, ids)]


def api_url(ats: str, ids: dict) -> str:
    if ats == "greenhouse":
        return api_urls(ats, ids)[0]
    if ats == "lever":
        base = "api.eu.lever.co" if ids["eu"] else "api.lever.co"
        return f"https://{base}/v0/postings/{ids['board']}/{ids['job']}"
    if ats == "ashby":
        return f"https://api.ashbyhq.com/posting-api/job-board/{ids['board']}"
    raise ValueError(ats)


def interpret(ats: str, ids: dict, status: int, body: dict | None) -> Check:
    """Turn an API answer into a verdict. Pure, so it is tested without the network."""
    if status == 404:
        return Check(False, ats, "not on the board any more")
    if status != 200 or body is None:
        return Check(None, ats, f"API answered {status}")
    if ats == "ashby":
        for job in body.get("jobs", []):
            if str(job.get("id")) == ids["job"] or ids["job"] in str(job.get("jobUrl", "")):
                return Check(bool(job.get("isListed", True)), ats, "listed", job.get("title", ""))
        return Check(False, ats, "not on the board any more")
    title = body.get("title") or body.get("text") or ""
    return Check(True, ats, "open", title)


def check(url: str) -> Check:
    parsed = parse(url)
    if not parsed:
        return Check(None, "unknown", "ATS not supported yet; check by hand")
    ats, ids = parsed
    result = Check(None, ats, "no API answered")
    for url in api_urls(ats, ids):
        if url in _board_cache:
            return interpret(ats, ids, 200, _board_cache[url])
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                body = json.load(r)
                if ats == "ashby":
                    _board_cache[url] = body
                return interpret(ats, ids, r.status, body)
        except urllib.error.HTTPError as e:
            result = interpret(ats, ids, e.code, None)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            result = Check(None, ats, f"network error: {e}")
    return result
