"""Find postings on LinkedIn, Indeed and (for India) Naukri with JobSpy (MIT, optional install: pip install python-jobspy).

Boards are good for discovery and bad for links: aggregator URLs expire and redirect. So every
board hit is only a lead; HandyHire keeps the company's own ATS link when the board gives one, and
`handyhire verify` must pass before a role reaches the shortlist.
"""

# JobSpy names countries in lower case; these are the ones people type differently.
COUNTRY_NAMES = {"uae": "united arab emirates", "emirates": "united arab emirates",
                 "uk": "united kingdom", "usa": "usa", "us": "usa", "nl": "netherlands"}


def sites_for(country: str) -> list[str]:
    """LinkedIn and Indeed work everywhere; Naukri only makes sense for India."""
    sites = ["linkedin", "indeed"]
    if country == "india":
        sites.append("naukri")
    return sites


def find(term: str, location: str, country: str, hours_old: int = 168, limit: int = 30) -> list[dict]:
    try:
        from jobspy import scrape_jobs
    except ImportError as e:  # keep the core install dependency-free
        raise SystemExit("Board search needs JobSpy: pip install python-jobspy") from e
    name = COUNTRY_NAMES.get(country.strip().lower(), country.strip().lower())
    df = scrape_jobs(site_name=sites_for(name), search_term=term, location=location,
                     country_indeed=name, hours_old=hours_old, results_wanted=limit)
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
