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


def check_preview(dispatch_text):
    lines = dispatch_text.split("\n")
    if len(lines) < 2:
        return ["preview missing"]
    parts = lines[1].strip().lower().split("preview:")
    if len(parts) < 2 or parts[0] != "":
        return ["preview missing"]
    if len(parts[1].strip()) > 90:
        return ["line 2: preview too long"]
    return []


def check_greeting(dispatch_text):
    if "{{first_name}}" not in dispatch_text:
        return ["no {{first_name}} greeting"]
    return []


def check_link(dispatch_text):
    links = 0
    line_number = 0
    for line in dispatch_text.split("\n"):
        line_number = line_number + 1
        links = links + len(line.split("](http")) - 1
        if links > 1:
            return ["line " + str(line_number) + ": more than one link"]
    if links == 0:
        return ["no link"]
    return []


def check_footer(dispatch_text):
    if "\nYou're getting this because" not in dispatch_text:
        return ["footer missing"]
    if "Opt out: {{opt_out_url}}" not in dispatch_text:
        return ["footer missing"]
    filled = []
    footer_line = 0
    line_number = 0
    for line in dispatch_text.split("\n"):
        line_number = line_number + 1
        if line.strip() != "":
            filled = filled + [line.strip()]
        parts = line.strip().split("You're getting this because")
        if footer_line == 0 and len(parts) > 1 and parts[0] == "":
            footer_line = line_number
    not_at_end = ["line " + str(footer_line) + ": footer not at the end"]
    if len(filled) < 2:
        return not_at_end
    second_last = filled[len(filled) - 2]
    last = filled[len(filled) - 1]
    if second_last.split("You're getting this because")[0] != "":
        return not_at_end
    if "Opt out: {{opt_out_url}}" not in last:
        return not_at_end
    return []


def check_dispatch(dispatch_text):
    problems = []
    for problem in check_subject(dispatch_text):
        if problem == "missing":
            problems = problems + [problem]
        else:
            problems = problems + ["line 1: " + problem]
    problems = problems + check_preview(dispatch_text)
    problems = problems + check_greeting(dispatch_text)
    problems = problems + check_link(dispatch_text)
    problems = problems + check_footer(dispatch_text)
    return problems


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

if "check" in sys.argv:
    dispatch_text = open(sys.argv[2], encoding="utf-8").read()
    problems = check_dispatch(dispatch_text)
    if problems == []:
        print("OK")
    else:
        for problem in problems:
            print(problem)
        sys.exit(1)
