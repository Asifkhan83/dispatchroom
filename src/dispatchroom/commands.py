import sys
from datetime import date

from dispatchroom.vendors import count_vendors, count_by_group, count_valid_consent
from dispatchroom.vendors import count_since, count_since_days, next_dispatch
from dispatchroom.dispatch import read_dispatch
from dispatchroom.checks import check_dispatch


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


def main():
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
        dispatch_text = read_dispatch(sys.argv[2])
        problems = check_dispatch(dispatch_text)
        if problems == []:
            print("OK")
        else:
            for problem in problems:
                print(problem)
            sys.exit(1)
