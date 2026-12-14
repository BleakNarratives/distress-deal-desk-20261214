# Distress Deal Desk — 2026-12-14

A new pipeline assembled entirely from existing pieces of the scout codebase:

| Stage | Piece | Source |
|---|---|---|
| Detector | ChronoScouts SEC 8-K distress flags | `~/ChronoScouts` + `~/scout-swarm-20261213/reports/backtest_audit_refresh.json` |
| Ranker | confidence × 72h decay effective score | scout-swarm Phase 5 audit |
| Playbooks | Mrs-Higgins-SaaS scout product catalog (27) | `/storage/emulated/0/RECOVERY_ZONE/Mrs-Higgins-SaaS/saas_packages/` |
| Audiences | v2 audience tags (1,111 assets) | `~/scout-swarm-20261213/inventory/audience_tags.md` |
| Pitch voice | Chew Plumbing outreach template | Pitch-Scouting-Reports (published) |

Signal class → playbook → audience routing:
- Item 3.01 delisting → Capitulation Prediction Engine → portfolio_managers
- Item 2.06 impairment → Predictive Market Scout → portfolio_managers
- Item 1.02 termination → Passive Income Swarm → distributors
- Item 5.02 exec departure → Business Scout → executives

## Run
```
python3 scripts/deal_desk.py     # or: desk-run
```
Outputs land in `reports/` (briefs, JSON board, human-review outreach drafts). See `CRON_PLAN.md` for the 6h ZeroClaw cron.

## Caveats
- Filing-derived telemetry, **not investment advice**, not a backtest (no price series joined yet).
- Drafts are HUMAN-REVIEW ONLY. Nothing auto-sends anywhere.
