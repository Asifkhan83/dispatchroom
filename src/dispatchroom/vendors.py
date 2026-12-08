from dataclasses import dataclass
from datetime import date, timedelta


@dataclass
class Vendor:
    first_name: str
    last_name: str
    company: str
    email: str
    vendor_group: str
    onboarded_on: date
    consent: str


def read_lines(path: str) -> list[str]:
    file = open(path, encoding="utf-8")
    lines = file.readlines()
    file.close()
    return lines


def read_vendors(path: str) -> list[Vendor]:
    vendors = []
    for line in read_lines(path):
        row = line.split(",")
        if row[4] != "vendor_group":
            vendor = Vendor(
                first_name=row[0],
                last_name=row[1],
                company=row[2],
                email=row[3],
                vendor_group=row[4],
                onboarded_on=date.fromisoformat(row[5]),
                consent=row[6].strip(),
            )
            vendors = vendors + [vendor]
    return vendors


def count_vendors(path: str) -> int:
    return len(read_vendors(path))


def empty_groups(path: str) -> dict[str, int]:
    groups = {}
    for vendor in read_vendors(path):
        groups[vendor.vendor_group] = 0
    return groups


def count_by_group(path: str) -> dict[str, int]:
    groups = empty_groups("data/vendors.csv")
    for vendor in read_vendors(path):
        if vendor.vendor_group not in groups:
            groups[vendor.vendor_group] = 0
        groups[vendor.vendor_group] = groups[vendor.vendor_group] + 1
    return groups


def count_valid_consent(path: str) -> int:
    valid = ["vendor agreement", "opted in", "trade show"]
    count = 0
    for vendor in read_vendors(path):
        if vendor.consent in valid:
            count = count + 1
    return count


def count_since(path: str, start: date, run_date: date) -> int:
    count = 0
    for vendor in read_vendors(path):
        if vendor.onboarded_on >= start and vendor.onboarded_on <= run_date:
            count = count + 1
    return count


def count_since_days(path: str, run_date: date, days: int) -> int:
    start = run_date - timedelta(days=days)
    return count_since(path, start, run_date)


def next_dispatch(run_date: date) -> date:
    if run_date.month == 12:
        first = date(run_date.year + 1, 1, 1)
    else:
        first = date(run_date.year, run_date.month + 1, 1)
    days_to_monday = (7 - first.weekday()) % 7
    return first + timedelta(days=days_to_monday)
