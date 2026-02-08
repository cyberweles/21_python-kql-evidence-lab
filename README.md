# Project #21 — Python + KQL Evidence Lab (IAM / Platform)

This lab focuses on platform-oriented evidence building using:
- **Python** (offline-first CSV parsing + aggregation)
- **KQL** (conceptual mirror queries for Log Analytics)

Core idea:
> Terraform defines intent. Logs show reality. Python + KQL connect the two.

## Workflow
1. Generate synthetic datasets:
   - `data/audit_group_changes.csv`
   - `data/signins.csv`
2. Run Python evidence scripts:
   - `python/analyze_audit.py`
   - `python/analyze_signins.py`
3. Build a small Markdown report:
   - `python/report_md.py`
4. Use KQL queries in `kql/` as the mirror logic.

## Outputs
- `out/unused_access_candidates.csv`
- `out/recent_privileged_group_changes.csv`
- `out/report.md`

## Scope
This is **not** SOC alerting or detection engineering. It is platform/IAM evidence work:
- lifecycle changes
- access usage vs assignment
- explainable, repeatable evidence
