from datetime import date, timedelta


def read_lines(path):
    file = open(path, encoding="utf-8")
    lines = file.readlines()
    file.close()
    return lines


def count_vendors(path):
    count = 0
    for line in read_lines(path):
        group = line.split(",")[4]
        if group != "vendor_group":
            count = count + 1
    return count


def empty_groups(path):
    groups = {}
    for line in read_lines(path):
        group = line.split(",")[4]
        if group != "vendor_group":
            groups[group] = 0
    return groups


def count_by_group(path):
    groups = empty_groups("data/vendors.csv")
    for line in read_lines(path):
        group = line.split(",")[4]
        if group != "vendor_group":
            if group not in groups:
                groups[group] = 0
            groups[group] = groups[group] + 1
    return groups


def count_valid_consent(path):
    valid = ["vendor agreement", "opted in", "trade show"]
    count = 0
    for line in read_lines(path):
        consent = line.split(",")[6].strip()
        if consent in valid:
            count = count + 1
    return count


def count_since(path, start, run_date):
    count = 0
    for line in read_lines(path):
        onboarded = line.split(",")[5]
        if onboarded != "onboarded_on":
            day = date.fromisoformat(onboarded)
            if day >= start and day <= run_date:
                count = count + 1
    return count


def count_since_days(path, run_date, days):
    start = run_date - timedelta(days=days)
    return count_since(path, start, run_date)


def next_dispatch(run_date):
    if run_date.month == 12:
        first = date(run_date.year + 1, 1, 1)
    else:
        first = date(run_date.year, run_date.month + 1, 1)
    days_to_monday = (7 - first.weekday()) % 7
    return first + timedelta(days=days_to_monday)
