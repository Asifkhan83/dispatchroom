import sys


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


def choose_path(words):
    if len(words) > 2:
        return words[2]
    return "data/vendors.csv"


if "vendors" in sys.argv:
    path = choose_path(sys.argv)
    print("Total vendors:", count_vendors(path))
    groups = count_by_group(path)
    for group in groups:
        print(group + ":", groups[group])
    print("Valid consent:", count_valid_consent(path))
