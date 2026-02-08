from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"

def read_csv(path: Path, limit: int = 10) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        r = csv.DictReader(f)
        rows = list(r)
    return rows[:limit]

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    unused = read_csv(OUT / "unused_access_candidates.csv", limit=12)
    priv = read_csv(OUT / "recent_privileged_group_changes.csv", limit=12)

    md = []
    md.append("# Python + KQL Evidence Lab (#21)\n")
    md.append("This report is generated offline from synthetic CSV datasets.\n")
    md.append("Goal: produce explainable evidence for IAM / platform decisions.\n")

    md.append("## Evidence 1 — Unused access candidates\n")
    md.append("Definition: users with no sign-in activity in the last 14 days (relative to max timestamp in dataset).\n")
    md.append(f"Sample (top {len(unused)} rows):\n")
    md.append("| user | last_seen_utc | days_since_last_seen |\n|---|---|---|\n")
    for r in unused:
        md.append(f"| {r['user']} | {r['last_seen_utc']} | {r['days_since_last_seen']} |\n")

    md.append("\n## Evidence 2 — Recent privileged group changes\n")
    md.append("Definition: group changes where group name suggests privileged access (e.g., contains `GLOBAL_ADMIN`), last 7 days.\n")
    md.append(f"Sample (top {len(priv)} rows):\n")
    md.append("| timestamp | operation | group | user | initiated_by | user_type |\n|---|---|---|---|---|---|\n")
    for r in priv:
        md.append(f"| {r['timestamp']} | {r['operation']} | {r['group']} | {r['user']} | {r['initiated_by']} | {r['user_type']} |\n")

    out_path = OUT / "report.md"
    out_path.write_text("".join(md), encoding="utf-8")
    print(f"OK: wrote {out_path}")

if __name__ == "__main__":
    main()
