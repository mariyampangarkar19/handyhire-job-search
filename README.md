# HandyHire

**The all-in-one job search toolkit for applying abroad. Find, verify, tailor, refer, practise.**

Most job-search tools do one thing: a resume builder, a board scraper, a tracker, an interview bot. HandyHire puts the whole loop in one repo, as small pieces that work on their own or together: find roles, check they are still open, decide go or skip, tailor the resume truthfully, write the letter, ask for a referral, track it and practise for the interview.

It is built around three things the others mostly skip:

- **Borders.** Your profile says where you have the right to work. Roles that need it and you don't have it are dropped; roles that offer sponsorship or relocation move up. Made for UAE, EU and India searches, not just one country.
- **Dead links.** Every posting is checked against the ATS's own API (Greenhouse, Lever, Ashby) before you see it.
- **Truth.** Everything written for you comes from one facts file. No invented skills, numbers or emails, and nothing is ever sent or submitted for you.

## What's in the box

| Stage | Piece | Type |
|---|---|---|
| Find | `python -m handyhire find "<term>" "<location>" <country>` (LinkedIn and Indeed, plus Naukri for India, via [JobSpy](https://github.com/speedyapply/JobSpy)) | CLI |
| Verify | `python -m handyhire verify roles.json` | CLI |
| Decide | `python -m handyhire score roles.json` and [`handyhire-go-or-skip`](skills/handyhire-go-or-skip/SKILL.md) | CLI + skill |
| Remember | [`handyhire-experience-miner`](skills/handyhire-experience-miner/SKILL.md): finds experience your resume forgot | skill |
| Tailor | [`handyhire-tailor`](skills/handyhire-tailor/SKILL.md) and `resumes/build_resumes.py` (every resume version from one source) | skill + script |
| Write | [`handyhire-cover-letter`](skills/handyhire-cover-letter/SKILL.md) | skill |
| Ask | [`handyhire-referral`](skills/handyhire-referral/SKILL.md): one senior contact, one real hook, a short note | skill |
| Track | `tools/tracker.py` (Excel, dedupe, resume routing) and `tools/sheet_rows.py` (Google Sheets) | script |
| Practise | [`handyhire-interview-coach`](skills/handyhire-interview-coach/SKILL.md): mock questions, scored answers, a story bank | skill |

## Quick start

```bash
git clone https://github.com/mariyampangarkar19/handyhire-job-search && cd handyhire-job-search
cp profile.example.toml profile.toml   # your markets, right to work, skills
cp facts.example.md facts.md           # the only facts anything may claim about you
pip install -e .                       # Python 3.11+; use ".[boards]" to add board search

handyhire pipeline examples/roles.example.json   # verify, then score, keep what's live and a go
mkdir -p ~/.claude/skills && cp -r skills/handyhire-* ~/.claude/skills/   # install the skills
```

See [`docs/ROADMAP.md`](docs/ROADMAP.md) for what's next.

## The scheduled pipeline

I run HandyHire for my own search as a scheduled pipeline: it scores postings against a skills profile, checks every posting is still live, and hands me a short, ranked list. For big companies it also finds a senior person worth asking for a referral and drafts the message. It never applies or sends anything.

> **Status:** in daily use since 18 Oct 2026.

### How it works

| Step | How |
|---|---|
| **Source** | Parallel LLM sub-agents search company career pages and ATS boards (Greenhouse, Lever, Ashby, Workday, Workable) per market, following the rules in [`docs/SEARCH_RULES.md`](docs/SEARCH_RULES.md). |
| **Score** | Each role gets a 1–5 fit score from a rubric: stack overlap, years asked and domain. Only 4s and 5s are kept; senior titles and 5+ year asks are dropped. |
| **Verify** | Each posting is re-checked through the ATS's own API (for example Greenhouse `boards-api`, Lever `postings`, Ashby `posting-api`). Dead or redirected links never reach the list. |
| **Match resume** | [`tools/tracker.py`](tools/tracker.py) maps the job title to the best-matching resume version and flags keywords from the posting that are missing from it. |
| **Decide the route** | Each role is marked **Apply now** (startups and mid-size firms, where a direct application gets read) or **Referral first** (large companies and MNCs, where cold applications are auto-screened). Stretch roles are dropped rather than kept on hope. |
| **Outreach** | For referral-first roles, research sub-agents find one senior person near the role (site head, CTO, engineering or AI director) and one recent public hook, each with a source URL. Drafts are deliberately bold rather than polite boilerplate: hook first, one memorable proof point, a clear ask. Because LinkedIn caps personalised invites, only the 3 strongest contacts each week get a connection note (max 300 characters); the rest get a no-note request, a message for after they accept, and an email backup with a likely-format address flagged "verify first". Only facts from the resume source are used. |
| **Track** | Rows go to a Google Sheet the person edits by hand, deduplicated against everything seen before. Drafts go to an `Outreach` tab in the same sheet with a status dropdown (Drafted, Note sent, Connected, Replied, Referred, No reply). A read-only inbox pass keeps statuses up to date. |
| **Report** | A short summary after each run with the top 3 roles, and a weekly review. |

```mermaid
flowchart LR
    T[Scheduler<br/>3x per weekday] --> O[Orchestrator]
    O --> A1[Sub-agent: market 1]
    O --> A2[Sub-agent: market 2]
    O --> A3[Sub-agent: market 3]
    A1 & A2 & A3 --> S[Rubric scoring]
    S --> V[Live-posting check<br/>ATS APIs]
    V --> TR[tracker.py<br/>dedupe + routing]
    TR --> R{Route}
    R -->|Apply now| GS[(Google Sheet<br/>Applications tab)]
    R -->|Referral first| RA[Research sub-agents<br/>senior contact + hook]
    RA --> D[Draft note, message<br/>+ email backup]
    D --> OT[(Outreach tab)]
    GS & OT --> H[Person reviews, applies and sends]
```

### Design choices

- **A human makes every decision.** HandyHire ranks, verifies and drafts; it has no ability to submit applications or send messages.
- **Referrals beat volume.** Cold applications to large companies are mostly screened by software, so the pipeline changed in November: fewer, better-fit roles, and for big companies a short, specific note to a senior person before applying. Every draft cites its hook and uses only verified facts.
- **Verification beats search.** The first version trusted aggregators and many roles were already closed. Checking every posting against the ATS API fixed that.
- **Rules live in a plain file.** The rubric and filters are one Markdown file, so behaviour changes without code changes and every run is consistent.
- **The profile is config.** The same engine can match any skills profile to any set of postings.

### Evals (in progress)

Every shortlisted role ends with a person's decision to act on it or skip it. Those decisions make a labelled dataset for measuring the ranking:

- Precision of the top 20 against roles the person chose
- Rank correlation between fit score and those choices
- Tracked over time, so every rubric change shows whether it helped

### Tracker commands

```bash
python3 tools/tracker.py create                          # new tracker workbook
python3 tools/tracker.py add examples/roles.example.json # add roles (skips duplicates)
cd tools && python3 sheet_rows.py 1 2                    # rows in Google Sheet layout
```

Other tracker commands: `expire <ids>`, `remove <ids>` and `relink <file.json>`.

`resumes/build_resumes.py` builds every resume version from one source of facts, and `resumes/render.js` prints each to a one-page A4 PDF with Playwright.

## How it was built

Orchestration runs on scheduled [Claude Code](https://claude.ai/code) sessions that read [`docs/AGENT_PROMPT.md`](docs/AGENT_PROMPT.md) and the rules file, fan the search out to sub-agents, and use Google Sheets and Gmail connectors. I designed the workflow, the rubric and the rules, and I iterate on them daily based on the results.

---
Mariyam Pangarkar · [LinkedIn](https://linkedin.com/in/mariyam-pangarkar) · [Portfolio](https://mariyampangarkar19.github.io)
