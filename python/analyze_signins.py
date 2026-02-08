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
    with (DATA / "signins.csv").open("r", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            row["ts"] = parse_ts(row["timestamp"])
            rows.append(row)

    now = max(r["ts"] for r in rows) if rows else datetime.now(timezone.utc)
    cutoff = now - timedelta(days=14)

    last_seen: dict[str, datetime] = {}
    by_user_type: dict[str, int] = {}
    app_hits: dict[str, int] = {}

    for r in rows:
        u = r["user"]
        last_seen[u] = max(last_seen.get(u, r["ts"]), r["ts"])
        by_user_type[r["user_type"]] = by_user_type.get(r["user_type"], 0) + 1
        app_hits[r["app"]] = app_hits.get(r["app"], 0) + 1

    unused = sorted(
        [(u, ts) for u, ts in last_seen.items() if ts < cutoff],
        key=lambda x: x[1]
    )

    # Write evidence extract
    out_csv = OUT / "unused_access_candidates.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["user", "last_seen_utc", "days_since_last_seen"])
        for u, ts in unused:
            days = (now - ts).days
            w.writerow([u, ts.isoformat().replace("+00:00", "Z"), days])

    print("=== Sign-in baseline (synthetic) ===")
    print(f"Time window end (max timestamp): {now.isoformat().replace('+00:00','Z')}")
    print(f"Users total: {len(last_seen)}")
    print(f"Unused candidates (no sign-in in last 14 days): {len(unused)}")
    print(f"Evidence written: {out_csv}")

    print("\nEvents by user_type:")
    for k in sorted(by_user_type):
        print(f"  {k}: {by_user_type[k]}")

    print("\nTop apps:")
    for app, cnt in sorted(app_hits.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  {app}: {cnt}")

if __name__ == "__main__":
    main()
