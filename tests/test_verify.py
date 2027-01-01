from handyhire.verify import api_url, interpret, parse


def test_parse_greenhouse_eu():
    ats, ids = parse("https://job-boards.eu.greenhouse.io/ziina/jobs/4628538101")
    assert ats == "greenhouse" and ids["board"] == "ziina" and ids["job"] == "4628538101"
    assert api_url(ats, ids) == "https://boards-api.eu.greenhouse.io/v1/boards/ziina/jobs/4628538101"


def test_parse_greenhouse_gh_jid():
    ats, ids = parse("https://boards.greenhouse.io/acme?gh_jid=123")
    assert (ats, ids["board"], ids["job"]) == ("greenhouse", "acme", "123")


def test_parse_lever_and_ashby():
    assert parse("https://jobs.lever.co/acme/abc-123")[0] == "lever"
    assert api_url(*parse("https://jobs.eu.lever.co/acme/abc")) == "https://api.eu.lever.co/v0/postings/acme/abc"
    ats, ids = parse("https://jobs.ashbyhq.com/acme/0f1e")
    assert ats == "ashby" and api_url(ats, ids) == "https://api.ashbyhq.com/posting-api/job-board/acme"


def test_unsupported():
    assert parse("https://careers.example.com/job/1") is None


def test_interpret():
    gh = ("greenhouse", {"board": "a", "job": "1", "eu": False})
    assert interpret(*gh, 404, None).live is False
    assert interpret(*gh, 200, {"title": "Engineer"}).title == "Engineer"
    assert interpret(*gh, 500, None).live is None
    ashby = ("ashby", {"board": "a", "job": "x1"})
    assert interpret(*ashby, 200, {"jobs": [{"id": "x1", "title": "Eng", "isListed": True}]}).live
    assert interpret(*ashby, 200, {"jobs": [{"id": "other"}]}).live is False


def test_eu_greenhouse_falls_back_to_global_host(monkeypatch):
    import io
    import json
    import urllib.error

    from handyhire import verify

    tried = []

    class Resp(io.BytesIO):
        status = 200
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def opener(req, timeout):
        tried.append(req.full_url)
        if ".eu." in req.full_url:
            raise urllib.error.URLError("no such host")
        return Resp(json.dumps({"title": "Engineer"}).encode())

    monkeypatch.setattr(verify.urllib.request, "urlopen", opener)
    c = verify.check("https://job-boards.eu.greenhouse.io/acme/jobs/1")
    assert c.live and c.title == "Engineer"
    assert tried == ["https://boards-api.eu.greenhouse.io/v1/boards/acme/jobs/1",
                     "https://boards-api.greenhouse.io/v1/boards/acme/jobs/1"]


def test_crafted_links_are_refused():
    assert parse("https://jobs.lever.co/acme/..%2F..%2Fadmin") is None
    assert parse("https://boards.greenhouse.io/acme/jobs/1?x=1") is not None
    assert parse("https://evil-greenhouse.io/acme/jobs/1") is None
    assert parse("https://jobs.lever.co.evil.com/acme/abc") is None
