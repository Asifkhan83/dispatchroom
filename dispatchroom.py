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


def count_by_group(path):
    groups = {}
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


if "vendors" in sys.argv:
    print("Total vendors:", count_vendors("data/vendors.csv"))
    groups = count_by_group("data/vendors.csv")
    for group in groups:
        print(group + ":", groups[group])
    print("Valid consent:", count_valid_consent("data/vendors.csv"))
