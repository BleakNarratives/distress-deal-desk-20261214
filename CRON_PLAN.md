# Cron Plan — Distress Deal Desk

## Job: `distress-deal-desk-6h` (ZeroClaw cron, shell)
- **Schedule:** every 6 hours (`every_ms: 21600000`)
- **Command:** `python3 /data/data/com.termux/files/home/distress-deal-desk-20261214/scripts/deal_desk.py`
- **Writes:** ONLY inside this project (`reports/deal_briefs.md`, `reports/deal_desk.json`, `reports/outreach_drafts/*.txt`, `reports/REPORT.md`)
- **Reads:** `~/scout-swarm-20261213/reports/backtest_audit_refresh.json`, `inventory/audience_tags.md`, Mrs-Higgins-SaaS playbook catalog (all read-only)
- **Network:** none. **Sends:** none. Outreach drafts are human-review only — the cron never posts, emails, or publishes anything.
- **Disable:** `cron_remove` job `distress-deal-desk-6h`, or just delete the alias block. Manual run anytime: `desk-run`.

## Refresh chain
1. `morning-8k` alias (existing) → ChronoScouts EDGAR poll refreshes `fixtures/market_signals.json`
2. Re-audit in scout-swarm (`reports/backtest_audit_refresh.json`)
3. Deal Desk cron (or `desk-run`) → fresh ranked board + drafts within 6h

## Boot block / aliases (orderly, matching scout-swarm pattern)
- `~/.bashrc`: `# >>> distress-deal-desk-20261214 >>>` … `export DEAL_DESK_HOME=…`
- `~/.bash_aliases`: `desk-home`, `desk-run`, `desk-board`, `desk-drafts`
