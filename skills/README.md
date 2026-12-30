# HandyHire skills

Six skills that cover the human side of a job search: deciding, tailoring, writing, asking for referrals and practising. They work in Claude Code or any agent that reads `SKILL.md` folders, and they all read the same two files:

- `profile.toml` (copy `profile.example.toml`): markets, the right to work in each, titles, skills.
- `facts.md` (copy `facts.example.md`): the only source of truth about you. No skill may write a claim that is not in it.

| Skill | Use it when |
|---|---|
| [`handyhire-go-or-skip`](handyhire-go-or-skip/SKILL.md) | You have a posting and want a fast, honest verdict |
| [`handyhire-experience-miner`](handyhire-experience-miner/SKILL.md) | Your resume undersells you; it interviews you and adds to `facts.md` |
| [`handyhire-tailor`](handyhire-tailor/SKILL.md) | You're applying and want the resume matched to the posting, truthfully |
| [`handyhire-cover-letter`](handyhire-cover-letter/SKILL.md) | The application asks for a letter or a "why us" answer |
| [`handyhire-referral`](handyhire-referral/SKILL.md) | It's a big company and a cold application will be auto-screened |
| [`handyhire-interview-coach`](handyhire-interview-coach/SKILL.md) | You got the interview |

## Install

```bash
# from the repo root, for every project on this machine
mkdir -p ~/.claude/skills && cp -r skills/handyhire-* ~/.claude/skills/
```

Or copy them into a project's `.claude/skills/` to keep them local to it.
