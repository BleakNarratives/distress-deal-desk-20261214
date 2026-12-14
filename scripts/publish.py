#!/usr/bin/env python3
"""Publish distress-deal-desk-20261214 to GitHub (idempotent, secret-scanned)."""
import pathlib, subprocess, re, json

P = pathlib.Path("/data/data/com.termux/files/home/distress-deal-desk-20261214")
REPO = "BleakNarratives/distress-deal-desk-20261214"
SECRET = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BEGIN .*PRIVATE KEY|Bearer\s+\S{20,}|(password|api[_-]?key|secret|token)\s*[:=]\s*\S+)", re.I)

def run(args, cwd=None, timeout=180):
    try:
        r = subprocess.run(args, cwd=str(cwd) if cwd else None, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or ""), (r.stderr or "")
    except Exception as e:
        return -1, "", str(e)[:800]

gi = P / ".gitignore"
if not gi.exists():
    gi.write_text("__pycache__/\n*.pyc\n.env\n*.db\n*.key\n*token*\n*secret*\n")

hits = []
for p in P.rglob("*"):
    if p.is_file() and ".git" not in p.parts and p.name != "publish.py":  # scanner matches its own regex otherwise
        try:
            if SECRET.search(p.read_text(errors="ignore")):
                hits.append(str(p.relative_to(P)))
        except Exception:
            pass
print("SECRET_HITS:", hits)
if hits:
    print("BLOCKED: secret-pattern hits, not publishing")
    raise SystemExit(1)

rc, o, e = run(["gh", "repo", "view", REPO, "--json", "url,name,isPrivate"])
exists = rc == 0
print("REPO_EXISTS:", exists, (o + e).strip()[:300])

if not (P / ".git").exists():
    run(["git", "init", "-b", "main"], cwd=P)
run(["git", "-C", str(P), "add", "-A"])
rc, o, e = run(["git", "-C", str(P), "status", "--porcelain"])
if o.strip():
    rc, o, e = run(["git", "-C", str(P), "commit", "-m", "Distress Deal Desk: 8-K flags -> ranked briefs -> playbook-matched outreach drafts"])
    print("COMMIT:", rc, (o + e).strip()[-300:])
else:
    print("COMMIT: clean, nothing to commit")

if exists:
    rc, o, e = run(["git", "-C", str(P), "remote", "get-url", "origin"])
    if rc != 0:
        run(["git", "-C", str(P), "remote", "add", "origin", f"https://github.com/{REPO}.git"])
    rc, o, e = run(["git", "-C", str(P), "push", "-u", "origin", "main"])
    print("PUSH:", rc, (o + e).strip()[-400:])
else:
    rc, o, e = run(["gh", "repo", "create", REPO, "--public", f"--source={P}", "--remote=origin", "--push",
                   "--description", "Distress Deal Desk: ChronoScouts 8-K signals ranked, playbook-matched, draft outreach (human-gated)"])
    print("CREATE:", rc, (o + e).strip()[-500:])

rc, o, e = run(["gh", "repo", "view", REPO, "--json", "url,name,isPrivate"])
print("REPO_AFTER:", (o + e).strip()[:400])
rc, o, e = run(["git", "-C", str(P), "log", "--oneline", "-3"])
print("LOG:\n", o)
rc, o, e = run(["git", "-C", str(P), "status", "--short"])
print("STATUS_AFTER:", repr(o.strip()))
print(json.dumps({"secret_hits": hits, "repo_exists_before": exists}))
