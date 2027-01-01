# Search rules (example)

The scheduled agent reads this file at the start of every run, so behaviour changes without code changes. It is written as instructions to the agent. This is a worked example for a mid-level engineer searching in the UAE, the EU and India: copy it and change the markets, roles and limits to your own.

## Goal
Only the best fits. Up to 15 roles per run; fewer is fine.

## Who counts as a good employer
- **UAE:** established, legitimate companies. Nothing vague, scammy or from recruitment agencies.
- **EU (Germany, Netherlands, Ireland, Luxembourg):** reputable employers. If the candidate has no EU right to work, prefer roles that state visa sponsorship, relocation support or the EU Blue Card, and skip roles that say "no sponsorship" or "must already have the right to work". Skip roles that need a local language.
- **India:** well-paying product companies, global capability centres and established scale-ups. No body shops.

## Role fit
- Profile comes from `profile.toml` (titles, skills, years, markets).
- Fit 4–5 only: 5 meets nearly all requirements, 4 has one gap that can be learnt quickly.
- Skip: Senior/Staff/Lead/Principal titles, 5+ years asked, roles whose main language is outside the profile, pure pre-sales roles, roles needing a Master's or PhD.
- `handyhire score` applies the hard rules; the agent only judges what the rules can't.

## Link rules
- Keep only links confirmed live on the company's own careers page or ATS: the page shows company, role and description, no "closed" or "no longer accepting" text, and no redirect to a search page.
- Run `handyhire verify` before anything reaches the list. For ATSs it doesn't cover yet, confirm through the ATS's own API (for example Workday's cxs endpoint or SmartRecruiters' postings API) or drop the role.
- Never use aggregator links (Indeed, Glassdoor and similar) in the final list; use them only to discover the company's own posting.
- Skip anything already in the tracker or on the deleted list (`deleted.txt`), and add every removed row to `deleted.txt`.

## Resume routing
`tools/tracker.py` picks a resume version from the job title (AI Engineer, Software Engineer or Technical Analyst in this example). A manual override column handles misroutes.

## Tracker
The person's spreadsheet is the source of truth and they edit it by hand, so read it fresh at the start of each run, apply their changes (deleted rows, new statuses) and never overwrite their edits. `tools/tracker.py add` dedupes and assigns IDs; `tools/sheet_rows.py` prints rows in the sheet layout.

## Apply now vs referral first
- **Apply now:** startups and small or mid-size firms, where a direct application gets read.
- **Referral first:** large companies and MNCs, where cold applications are screened by software. Use the `handyhire-referral` skill: one senior person from public sources, one recent real hook with its source URL, a connection note (max 300 characters) and a short message. The person sends everything themselves and applies the same day.

## Outreach style
Warm, specific and short: open with something recent and real about the person or company, give one proof point from `facts.md`, and make one clear ask. Emails guessed from a company's address format are labelled "likely format, verify first". Never invent facts.
