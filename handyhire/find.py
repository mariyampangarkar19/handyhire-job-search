"""Find postings on the big boards with JobSpy (MIT, optional install: pip install python-jobspy).

Boards are good for discovery and bad for links: aggregator URLs expire and redirect. So every
board hit is only a lead; HandyHire keeps the company's own ATS link when the board gives one, and
`handyhire verify` must pass before a role reaches the shortlist.
"""

SITES = ["linkedin", "indeed", "glassdoor", "naukri"]


def find(term: str, location: str, country: str, hours_old: int = 168, limit: int = 30) -> list[dict]:
    try:
        from jobspy import scrape_jobs
    except ImportError as e:  # keep the core install dependency-free
        raise SystemExit("Board search needs JobSpy: pip install python-jobspy") from e
    df = scrape_jobs(site_name=SITES, search_term=term, location=location,
                     country_indeed=country, hours_old=hours_old, results_wanted=limit)
    roles = []
    for row in df.to_dict("records"):
        url = row.get("job_url_direct") or row.get("job_url") or ""
        roles.append({
            "country": country, "city": row.get("location") or location,
            "company": row.get("company") or "", "title": row.get("title") or "",
            "url": url, "source": row.get("site") or "", "posted": str(row.get("date_posted") or ""),
            "description": row.get("description") or "", "key_skills": "",
            "direct_link": bool(row.get("job_url_direct")),
        })
    return roles
