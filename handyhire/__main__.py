"""Command line: handyhire <command>  (or python -m handyhire <command>)

  find   "<search term>" "<location>" <country> [-o roles.json]   leads from LinkedIn, Indeed (+ Naukri for India)
  verify roles.json [-o roles.json]                             is each posting still open? (ATS APIs)
  score  roles.json [--profile profile.toml] [-o shortlist.json]   go or skip, fit 1-5, reasons
  pipeline roles.json [--profile profile.toml] [-o shortlist.json] verify, then score, keep live + go
  eval   labelled.json [--profile profile.toml]                    accuracy of go/skip against labels

Files are plain JSON lists in the same shape as examples/roles.example.json, so every step can be
run, checked and edited on its own. tools/tracker.py adds the shortlist to the tracker.
"""
import argparse
import json
import sys
from pathlib import Path

from . import profile as profile_mod
from .score import score
from .verify import check


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _save(roles, out):
    text = json.dumps(roles, indent=1, ensure_ascii=False)
    if out:
        Path(out).write_text(text + "\n", encoding="utf-8")
        print(f"wrote {len(roles)} roles to {out}", file=sys.stderr)
    else:
        print(text)


def _profile(path):
    p = Path(path)
    if not p.exists():
        p = Path("profile.example.toml")
        if not p.exists():
            raise SystemExit(f"{path} not found. Copy profile.example.toml to profile.toml and edit it.")
        print(f"{path} not found, using {p}", file=sys.stderr)
    return profile_mod.load(p)


def cmd_verify(roles):
    counts = {True: 0, False: 0, None: 0}
    for r in roles:
        c = check(r.get("url", ""))
        r["live"], r["live_detail"] = c.live, f"{c.ats}: {c.detail}"
        counts[c.live] += 1
        print(f"{'LIVE' if c.live else 'DEAD' if c.live is False else '????'}  {r.get('company')} | {r.get('title')}  ({c.detail})", file=sys.stderr)
    print(f"verified {counts[True] + counts[False]} of {len(roles)}: {counts[True]} live, {counts[False]} dead, "
          f"{counts[None]} unknown (check those by hand)", file=sys.stderr)
    return roles


def cmd_score(roles, prof):
    for r in roles:
        v = score(r, prof)
        r["fit"], r["go"], r["why"], r["missing_skills"] = v.fit, v.go, "; ".join(v.reasons), v.missing_skills
        print(f"{'GO  ' if v.go else 'skip'}  fit {v.fit}  {r.get('company')} | {r.get('title')}  ({r['why']})", file=sys.stderr)
    return sorted(roles, key=lambda r: (-r["go"], -r["fit"]))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="handyhire", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find"); f.add_argument("term"); f.add_argument("location"); f.add_argument("country")
    for name in ("verify", "score", "pipeline", "eval"):
        s = sub.add_parser(name); s.add_argument("roles")
        if name != "verify":
            s.add_argument("--profile", default="profile.toml")
    for s in sub.choices.values():
        s.add_argument("-o", "--out")
    a = ap.parse_args(argv)

    if a.cmd == "find":
        from .find import find
        _save(find(a.term, a.location, a.country), a.out)
    elif a.cmd == "verify":
        _save(cmd_verify(_load(a.roles)), a.out)
    elif a.cmd == "score":
        _save(cmd_score(_load(a.roles), _profile(a.profile)), a.out)
    elif a.cmd == "eval":
        from .evaluate import evaluate
        result = evaluate(_load(a.roles), _profile(a.profile))
        for m in result.pop("misses"):
            print("MISS", m, file=sys.stderr)
        print(json.dumps(result))
    elif a.cmd == "pipeline":
        roles = [r for r in cmd_verify(_load(a.roles)) if r["live"] is not False]
        _save([r for r in cmd_score(roles, _profile(a.profile)) if r["go"]], a.out)


if __name__ == "__main__":
    main()
