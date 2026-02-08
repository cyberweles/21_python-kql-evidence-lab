# Evidence Pack #1 (v1.0)

## Evidence 1 — Unused access candidates (last 14 days)
Definition: users with no sign-in activity in the last 14 days (relative to dataset max timestamp).
Result: 2 candidates were identified in `out/unused_access_candidates.csv`.
Use: access review candidates (cleanup / offboarding check / license optimization).

## Evidence 2 — Privileged group change hygiene (break-glass)
Definition: group changes where group name indicates privileged access (e.g., contains `GLOBAL_ADMIN`).
Result: privileged-related changes are rare (3 out of 240 audit events).
Use: supports the claim that break-glass membership changes are not happening frequently.

## Evidence 3 — Group churn baseline (IAM lifecycle signal)
Finding: churn concentrates in business-relevant groups (Finance / POS / Store Manager), while emergency admin group churn is low.
Use: helps prioritize which groups need tighter lifecycle controls and periodic access review.
