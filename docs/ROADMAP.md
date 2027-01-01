# Roadmap

HandyHire covers a job search end to end: find, verify, decide, tailor, write, ask, track, practise and measure. Each stage is a small module or skill you can use on its own.

## Done
- **Track**: `tools/tracker.py` (Excel tracker with dedupe, resume routing and keyword gaps) and `tools/sheet_rows.py` (Google Sheet rows).
- **Resumes from one source**: `resumes/build_resumes.py` + `resumes/render.js`.
- **Find**: `python -m handyhire find` (LinkedIn, Indeed and Naukri through JobSpy).
- **Verify**: `python -m handyhire verify` (Greenhouse, Lever, Ashby APIs).
- **Go or skip**: `python -m handyhire score` (title level, years, right to work, main language, skills overlap, sponsorship boost).
- **Skills**: go-or-skip, experience miner, tailor, cover letter, referral, interview coach.

## Next
1. **More ATS checks**: Workable, SmartRecruiters, Workday (POST), Recruitee, Personio, Bayt, Naukri direct links.
2. **Career-page watcher**: a list of companies and their ATS board tokens, checked daily for new roles that pass `score`.
3. **Visa layer**: per-country notes (EU Blue Card salary floors, UAE, India) so the score can flag a role that pays under a visa threshold.
4. **Dashboard**: a single static page over the tracker JSON: pipeline by stage, response rate by market and by resume.
5. **Evals**: a labelled set of go/skip decisions, with precision of the top 20 tracked on every rubric change.
6. **One-command install**: publish to PyPI (`pipx install handyhire`) and ship the skills as a Claude Code plugin.

## Never
- Auto-applying or auto-sending. A person reads every role and every message.
- Writing any claim that isn't in `facts.md`.
