# Python + KQL Evidence Lab (#21)
This report is generated offline from synthetic CSV datasets.
Goal: produce explainable evidence for IAM / platform decisions.
## Evidence 1 — Unused access candidates
Definition: users with no sign-in activity in the last 14 days (relative to max timestamp in dataset).
Sample (top 2 rows):
| user | last_seen_utc | days_since_last_seen |
|---|---|---|
| guest.ann@guest.local | 2026-01-25T04:34:39Z | 14 |
| vendor.sara@ext.local | 2026-01-25T06:37:39Z | 14 |

## Evidence 2 — Recent privileged group changes
Definition: group changes where group name suggests privileged access (e.g., contains `GLOBAL_ADMIN`), last 7 days.
Sample (top 0 rows):
| timestamp | operation | group | user | initiated_by | user_type |
|---|---|---|---|---|---|
