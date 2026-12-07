import sys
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


def check_subject(dispatch_text):
    first_line = dispatch_text.split("\n")[0].strip()
    parts = first_line.lower().split("subject:")
    if len(parts) < 2 or parts[0] != "":
        return ["missing"]
    subject = parts[1].strip()
    if subject == "":
        return ["empty"]
    if len(subject) > 50:
        return ["too long"]
    return []


def choose_path(words):
    if len(words) > 2 and "--" not in words[2]:
        return words[2]
    return "data/vendors.csv"


def read_option(words, name, default):
    found = False
    for word in words:
        if found:
            return word
        if word == name:
            found = True
    return default


# The command line is the only place that reads today's date.
if "vendors" in sys.argv or "next-dispatch" in sys.argv:
    run_text = read_option(sys.argv, "--run-date", "")
    if run_text == "":
        run_date = date.today()
    else:
        run_date = date.fromisoformat(run_text)

if "next-dispatch" in sys.argv:
    print("Next dispatch:", next_dispatch(run_date))

if "vendors" in sys.argv:
    path = choose_path(sys.argv)
    print("Total vendors:", count_vendors(path))
    groups = count_by_group(path)
    for group in groups:
        print(group + ":", groups[group])
    print("Valid consent:", count_valid_consent(path))
    since = read_option(sys.argv, "--since-days", "")
    if since != "":
        print("Onboarded in the last", since, "days:", count_since_days(path, run_date, int(since)))
    since_text = read_option(sys.argv, "--since", "")
    if since_text != "":
        since_date = date.fromisoformat(since_text)
        print("Onboarded since", since_date, ":", count_since(path, since_date, run_date))
