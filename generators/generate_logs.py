from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def iso(dt: datetime) -> str:
    return (
        dt.astimezone(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def pick_user(users: list[str]) -> str:
    return random.choice(users)


def ensure_dirs() -> None:
    DATA.mkdir(parents=True, exist_ok=True)


def generate_audit(now: datetime) -> None:
    groups = [
        "GRP_BR_STORE_EMPLOYEE",
        "GRP_BR_STORE_MANAGER",
        "GRP_BR_VENDOR_USER",
        "GRP_BR_GLOBAL_ADMIN_EMERGENCY",
        "GRP_APP_POS_USER",
        "GRP_APP_FINANCE_READ",
    ]

    # IMPORTANT: weights correspond 1:1 to the groups list above
    group_weights = [20, 30, 25, 2, 40, 35]

    employees = ["alice@corp.local", "bob@corp.local", "maria@corp.local", "tom@corp.local"]
    managers = ["eva@corp.local"]
    vendors = ["vendor.john@ext.local", "vendor.sara@ext.local"]
    guests = ["guest.ann@guest.local"]

    initiated_by = ["system@corp.local", "admin@corp.local", "eva@corp.local"]

    rows: list[list[str]] = []
    start = now - timedelta(days=30)

    for _ in range(240):
        ts = start + timedelta(minutes=random.randint(0, 30 * 24 * 60))
        group = random.choices(groups, weights=group_weights, k=1)[0]

        # bias: privileged group changes are rarer and more admin-initiated
        if "GLOBAL_ADMIN" in group:
            user = pick_user(managers + employees)
            # more "JIT/break-glass": add and remove are closer to each other
            op = random.choices(["add_member", "remove_member"], weights=[55, 45], k=1)[0]
            actor = random.choices(initiated_by, weights=[10, 80, 10], k=1)[0]
        elif "VENDOR" in group:
            user = pick_user(vendors)
            op = random.choices(["add_member", "remove_member"], weights=[60, 40], k=1)[0]
            actor = random.choices(initiated_by, weights=[20, 60, 20], k=1)[0]
        else:
            user = pick_user(employees + managers + guests)
            op = random.choices(["add_member", "remove_member"], weights=[75, 25], k=1)[0]
            actor = random.choice(initiated_by)

        utype = (
            "vendor" if user in vendors else
            "guest" if user in guests else
            "manager" if user in managers else
            "employee"
        )

        rows.append([iso(ts), op, group, user, actor, utype])

    path = DATA / "audit_group_changes.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "operation", "group", "user", "initiated_by", "user_type"])
        w.writerows(sorted(rows, key=lambda r: r[0]))


def generate_signins(now: datetime) -> None:
    apps = ["M365", "POS", "ITSM", "FinanceApp", "SharePoint"]
    employees = ["alice@corp.local", "bob@corp.local", "maria@corp.local", "tom@corp.local"]
    managers = ["eva@corp.local"]
    vendors = ["vendor.john@ext.local", "vendor.sara@ext.local"]
    guests = ["guest.ann@guest.local"]

    all_users = employees + managers + vendors + guests

    rows: list[list[str]] = []
    start = now - timedelta(days=30)

    # These users will have NO sign-ins in the last 14 days (relative to dataset max timestamp).
    inactive_users = {"vendor.sara@ext.local", "guest.ann@guest.local"}

    for _ in range(900):
        user = random.choice(all_users)

        # default: any time within the 30-day window
        ts = start + timedelta(minutes=random.randint(0, 30 * 24 * 60))

        # inactive users: force activity to be older than ~14 days from "now"
        # (we place their events within the first 16 days from start of the 30-day window)
        if user in inactive_users:
            ts = start + timedelta(minutes=random.randint(0, 16 * 24 * 60))

        # bias usage: vendors use fewer apps, guests almost none
        if user in vendors:
            app = random.choice(["ITSM", "SharePoint"])
            result = random.choices(["success", "failure"], weights=[92, 8], k=1)[0]
        elif user in guests:
            app = random.choice(["SharePoint"])
            result = random.choices(["success", "failure"], weights=[70, 30], k=1)[0]
        elif user in managers:
            app = random.choice(["M365", "FinanceApp", "SharePoint"])
            result = random.choices(["success", "failure"], weights=[96, 4], k=1)[0]
        else:
            app = random.choice(apps)
            result = random.choices(["success", "failure"], weights=[94, 6], k=1)[0]

        utype = (
            "vendor" if user in vendors else
            "guest" if user in guests else
            "manager" if user in managers else
            "employee"
        )

        ip = f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"
        rows.append([iso(ts), user, app, result, utype, ip])

    path = DATA / "signins.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "user", "app", "result", "user_type", "ip"])
        w.writerows(sorted(rows, key=lambda r: r[0]))


def main() -> None:
    random.seed(21)  # stable-ish runs for learning & diffs
    ensure_dirs()
    now = datetime.now(timezone.utc)
    generate_audit(now)
    generate_signins(now)
    print("OK: generated data/audit_group_changes.csv and data/signins.csv")


if __name__ == "__main__":
    main()
