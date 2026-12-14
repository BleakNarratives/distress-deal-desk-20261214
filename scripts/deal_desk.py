#!/usr/bin/env python3
"""Distress Deal Desk — assemble a new pipeline from existing pieces.

Inputs (read-only):
  - ~/scout-swarm-20261213/reports/backtest_audit_refresh.json  (38 signals, conf x 72h decay)
  - ~/scout-swarm-20261213/inventory/audience_tags.md          (1,111 tagged assets)
  - /storage/emulated/0/RECOVERY_ZONE/Mrs-Higgins-SaaS/saas_packages/saas_packages/*.json (playbooks)
  - /storage/ED7B-AD5A/root_2026/Pitch-Scouting-Reports/Chew_Plumbing_pitch.txt (pitch template voice)

Outputs (this project only):
  - reports/deal_briefs.md            ranked, deduped distress briefs (top 12)
  - reports/deal_desk.json            machine-readable desk board
  - reports/outreach_drafts/*.txt     Chew-style HUMAN-REVIEW drafts (never auto-sent)
  - reports/REPORT.md                 summary

Pipeline logic:
  8-K distress flag -> dedupe amendments (8-K/A) -> rank by effective score
  -> signal-class playbook match (delisting->capitulation engine, exec exit->business scout,
     impairment->predictive market scout, termination->passive income swarm)
  -> audience routing (portfolio_managers / executives / angel_investors / distributors)
  -> outreach draft in the Chew pitch voice. ALL sends stay human-gated.
"""
import json, pathlib, re, collections, datetime

HOME = pathlib.Path("/data/data/com.termux/files/home")
P = HOME / "distress-deal-desk-20261214"
AUDIT = HOME / "scout-swarm-20261213/reports/backtest_audit_refresh.json"
TAGS = HOME / "scout-swarm-20261213/inventory/audience_tags.md"
PLAYBOOK_DIR = pathlib.Path("/storage/emulated/0/RECOVERY_ZONE/Mrs-Higgins-SaaS/saas_packages/saas_packages")
OUT = P / "reports/outreach_drafts"
NOW = datetime.datetime.now(datetime.timezone.utc).isoformat()

# --- playbook catalog (Mrs-Higgins-SaaS) ---
playbooks = {}
if PLAYBOOK_DIR.exists():
    for f in sorted(PLAYBOOK_DIR.glob("*.json")):
        try:
            d = json.loads(f.read_text(errors="ignore"))
            playbooks[f.stem] = {"name": d.get("name", f.stem), "tagline": d.get("tagline", ""),
                                 "price_sats": d.get("price_sats"), "pricing_model": d.get("pricing_model", ""),
                                 "features": d.get("features", [])}
        except Exception:
            pass

# --- audience counts from v2 tags (parse the md, no hardcoding drift) ---
aud_counts = {}
tags_text = TAGS.read_text(errors="ignore") if TAGS.exists() else ""
tags_text = tags_text.split("## Capability counts")[0]  # audience section only
for m in re.finditer(r"\*\*(\w+)\*\*:\s*(\d+)", tags_text):
    aud_counts[m.group(1)] = int(m.group(2))

# --- signal-class -> playbook + audience routing ---
def classify(sig_text):
    s = " ".join(sig_text).lower()
    if "3.01" in s or "delisting" in s:
        return ("capitulation_prediction_engine", "portfolio_managers",
                "exchange delisting notice — listing at risk, liquidity/stress event")
    if "2.06" in s or "impairment" in s:
        return ("predictive_market_scout", "portfolio_managers",
                "material asset impairment — balance-sheet stress flag")
    if "1.02" in s or "termination of material agreement" in s:
        return ("passive_income_swarm", "distributors",
                "material agreement terminated — counterparty/distribution disruption")
    if "5.02" in s or "departure" in s:
        return ("business_scout", "executives",
                "executive/director departure — leadership transition risk")
    return ("market_scout", "general_swarm_intel", "unclassified distress flag")

# --- load + dedupe (drop 8-K/A amendments of a company already listed) ---
audit = json.loads(AUDIT.read_text())
sigs = audit.get("signals", [])
def base_name(t):
    b = re.sub(r"^(8-K/A?)\s*-\s*", "", str(t)).strip().upper()
    return re.sub(r"[\s.,;:]+$", "", b)

seen, desk = {}, []
for s in sigs:
    b = base_name(s.get("ticker", ""))
    if b in seen:
        seen[b]["amendments"] += 1
        continue
    pb_key, audience, why = classify(s.get("signals") or [])
    entry = {"company": s.get("ticker"), "base": b, "severity": s.get("severity"),
             "confidence": s.get("confidence"), "effective_score": s.get("effective_score"),
             "rightness": s.get("rightness"), "age_days": s.get("age_days"),
             "flags": s.get("signals") or [], "playbook": pb_key,
             "playbook_name": playbooks.get(pb_key, {}).get("name", pb_key),
             "audience": audience, "why": why, "amendments": 0}
    seen[b] = entry
    desk.append(entry)
desk.sort(key=lambda e: -(e["effective_score"] or 0))

# --- briefs ---
OUT.mkdir(parents=True, exist_ok=True)
lines = [f"# Distress Deal Desk — {NOW}", "",
         f"Source: ChronoScouts 8-K audit ({len(sigs)} raw signals → {len(desk)} deduped companies)",
         f"Audience pools (v2 tags): {aud_counts}",
         f"Playbooks loaded: {len(playbooks)} ({', '.join(playbooks)})", "",
         "> Local-only. Outreach drafts are HUMAN-REVIEW ONLY — nothing auto-sends. No investment advice; telemetry/schema for evaluation.", "",
         "## Ranked desk board (top 12)"]
for i, e in enumerate(desk[:12], 1):
    lines.append(f"{i}. **{e['company']}** — eff {e['effective_score']} ({e['rightness']}, {e['severity']}, conf {e['confidence']}, age {e['age_days']}d)"
                 f"{' +'+str(e['amendments'])+' amendment(s)' if e['amendments'] else ''}")
    lines.append(f"   - Why: {e['why']} | Flags: {'; '.join(e['flags'])}")
    lines.append(f"   - Playbook: {e['playbook_name']} (`{e['playbook']}`) → audience: **{e['audience']}**")
(P / "reports/deal_briefs.md").write_text("\n".join(lines) + "\n")

# --- outreach drafts (Chew voice: situation -> specific problem -> what I built -> ask) ---
for _old in OUT.glob("*.txt"):
    _old.unlink()  # idempotent: no stale drafts from prior dedupe states

def slug(name):
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")[:40] or "company"

for e in desk[:6]:
    pb = playbooks.get(e["playbook"], {})
    feats = "; ".join(pb.get("features", [])) or "signal monitoring and alerting"
    draft = f"""============================================================
{e['company']} -- DISTRESS SIGNAL BRIEF
PREPARED BY: MIKE (via Distress Deal Desk)
DATE: {NOW[:10]}
STATUS: DRAFT -- HUMAN REVIEW BEFORE ANY SEND
============================================================

THE SITUATION -- WHAT I FOUND:
SEC 8-K filings flag {e['company']} for: {'; '.join(e['flags'])}.
Severity {e['severity']}, confidence {e['confidence']}, effective score
{e['effective_score']} after 72-hour decay ({e['age_days']} days old).

That combination tells me something specific:
{ e['why'].capitalize() }.
The window where this is a planning problem instead of a headline is short.

THE SPECIFIC PROBLEM:
Distress flags like this move faster than quarterly reviews.
By the time it shows up in a portfolio report, the price of being
early is gone -- and the price of being late is a delisting,
an impairment, or a leadership vacuum.

WHAT I BUILT:
The {pb.get('name', e['playbook'])} ({pb.get('tagline','')})
Features: {feats}.
Pricing model: {pb.get('pricing_model','')} ({pb.get('price_sats','')} sats list).

It watches exactly this class of signal so your team sees it
while it is still a decision, not a post-mortem.

============================================================
THE ASK:
20 minutes. I will walk your three most relevant flags from
this week's desk board. No commitment, no advice -- telemetry
and workflow only.
============================================================
"""
    (OUT / f"{slug(e['company'])}_draft.txt").write_text(draft)

board = {"generated": NOW, "raw_signals": len(sigs), "deduped_companies": len(desk),
         "audience_pools": aud_counts, "playbooks_loaded": len(playbooks),
         "top12": desk[:12], "drafts": sorted(p.name for p in OUT.glob("*.txt"))}
(P / "reports/deal_desk.json").write_text(json.dumps(board, indent=2) + "\n")

report = [f"# Distress Deal Desk — session report — {NOW}", "",
          "## What got assembled (from existing pieces, nothing new invented)",
          f"- **Detector:** ChronoScouts 8-K flags ({len(sigs)} raw → {len(desk)} deduped; amendments collapsed)",
          f"- **Ranker:** confidence × 72h decay effective score (top: {desk[0]['company']} @ {desk[0]['effective_score']})",
          f"- **Playbooks:** {len(playbooks)} Mrs-Higgins-SaaS scout products matched by signal class",
          f"- **Audiences:** v2 tag pools {aud_counts}",
          f"- **Pitch voice:** Chew Plumbing template (situation → problem → built → ask)", "",
          "## Top 5 on the board"]
for i, e in enumerate(desk[:5], 1):
    report.append(f"{i}. {e['company']} — {e['effective_score']} ({e['rightness']}) → {e['playbook_name']} → {e['audience']}")
report += ["", f"Drafts written (human-review only): {len(board['drafts'])} in reports/outreach_drafts/", "",
           "## Caveats (loud and clear)",
           "- Signals are filing-derived telemetry, NOT investment advice and NOT a backtest (no price series joined yet).",
           "- Drafts reference list pricing from the playbook catalog; verify before any real outreach.",
           "- No external sends. Cron wiring is proposed in CRON_PLAN.md, not enabled silently.", "",
           "## Next moves (your call)",
           "1. Red-pen a draft, pick a first human send (HN/PM email pack already exists in scout-swarm).",
           "2. Approve the 6h Deal Desk cron (see CRON_PLAN.md) — local writes only.",
           "3. Price-join backtest: join ticker prices to these flags for a real hit-rate."]
(P / "reports/REPORT.md").write_text("\n".join(report) + "\n")
print("\n".join(report))
print("\nDESK_DONE", json.dumps({"raw": len(sigs), "deduped": len(desk), "playbooks": len(playbooks), "drafts": len(board["drafts"])}))
