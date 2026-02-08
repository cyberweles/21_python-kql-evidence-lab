from __future__ import annotations

import csv
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "out"

def parse_ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    rows = []
    with (DATA / "audit_group_changes.csv").open("r", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            row["ts"] = parse_ts(row["timestamp"])
            rows.append(row)

    now = max(r["ts"] for r in rows) if rows else datetime.now(timezone.utc)
    last_7d = now - timedelta(days=7)

    # Evidence: group churn (adds/removes)
    group_add = {}
    group_rem = {}
    privileged_ops = 0

    # Evidence: “joiner/mover/leaver-ish” per user (adds/removes counts)
    user_add = {}
    user_rem = {}

    for r in rows:
        g = r["group"]
        op = r["operation"]
        u = r["user"]

        if op == "add_member":
            group_add[g] = group_add.get(g, 0) + 1
            user_add[u] = user_add.get(u, 0) + 1
        elif op == "remove_member":
            group_rem[g] = group_rem.get(g, 0) + 1
            user_rem[u] = user_rem.get(u, 0) + 1

        if "GLOBAL_ADMIN" in g or "PRIV" in g:
            privileged_ops += 1

    # Recent privileged changes (last 7 days)
    recent_priv = [
        r for r in rows
        if r["ts"] >= last_7d and ("GLOBAL_ADMIN" in r["group"] or "PRIV" in r["group"])
    ]

    out_csv = OUT / "recent_privileged_group_changes.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "operation", "group", "user", "initiated_by", "user_type"])
        for r in sorted(recent_priv, key=lambda x: x["timestamp"]):
            w.writerow([r["timestamp"], r["operation"], r["group"], r["user"], r["initiated_by"], r["user_type"]])

    print("=== Audit baseline (synthetic) ===")
    print(f"Time window end (max timestamp): {now.isoformat().replace('+00:00','Z')}")
    print(f"Total audit events: {len(rows)}")
    print(f"Privileged-related events (by name heuristic): {privileged_ops}")
    print(f"Recent privileged changes (last 7 days): {len(recent_priv)}")
    print(f"Evidence written: {out_csv}")

    print("\nTop churn groups (adds+removes):")
    churn = []
    for g in set(list(group_add.keys()) + list(group_rem.keys())):
        churn.append((g, group_add.get(g, 0) + group_rem.get(g, 0), group_add.get(g, 0), group_rem.get(g, 0)))
    for g, total, a, rm in sorted(churn, key=lambda x: x[1], reverse=True)[:6]:
        print(f"  {g}: total={total} (adds={a}, removes={rm})")

if __name__ == "__main__":
    main()
