import asyncio
import os
import sys
import time
from datetime import date

import httpx

from dispatchroom.vendors import count_vendors, count_by_group, count_valid_consent
from dispatchroom.vendors import count_since, count_since_days, next_dispatch
from dispatchroom.vendors import load_vendors, Problem
from dispatchroom.errors import StopError
from dispatchroom.dispatch import read_dispatch
from dispatchroom.checks import check_dispatch
from dispatchroom.plan import PlanEntry, write_plan, build_entries
from dispatchroom.send import read_settings, send_one, get_status
from dispatchroom.send_resend import send_one_with_resend
from dispatchroom.send_many import EntryResult, send_one_by_one, send_at_once_new_client


def choose_path(words: list[str]) -> str:
    if len(words) > 2 and "--" not in words[2]:
        return words[2]
    return "data/vendors.csv"


def read_option(words: list[str], name: str, default: str) -> str:
    found = False
    for word in words:
        if found:
            return word
        if word == name:
            found = True
    return default


def print_problems(problems: list[Problem]) -> None:
    for problem in problems:
        print("row " + str(problem.row) + " (" + problem.first_name + "), " + problem.field + ": " + problem.message)


def send_plan(entries: list[PlanEntry]) -> None:
    settings = read_settings(dict(os.environ))
    latency = float(read_option(sys.argv, "--latency", "0"))
    at_once = int(read_option(sys.argv, "--at-once", "0"))
    start = time.perf_counter()
    results: list[EntryResult] = []
    if at_once > 0:
        results = asyncio.run(send_at_once_new_client(settings, entries, latency, at_once))
    else:
        results = send_one_by_one(httpx.Client(), settings, entries, latency)
    seconds = time.perf_counter() - start
    sent = 0
    for result in results:
        if result.problem == "":
            sent = sent + 1
            print(result.to + ": sent " + result.id)
        else:
            print(result.to + ": " + result.problem)
    print("Sent", sent, "of", len(results), "in", round(seconds, 1), "seconds.")
    if sent < len(results):
        sys.exit(1)


def main() -> None:
    try:
        run_command()
    except StopError as error:
        print(error)
        sys.exit(2)


def run_command() -> None:
    # The command line is the only place that reads today's date.
    run_text = read_option(sys.argv, "--run-date", "")
    if run_text == "":
        run_date = date.today()
    else:
        run_date = date.fromisoformat(run_text)

    if "next-dispatch" in sys.argv:
        print("Next dispatch:", next_dispatch(run_date))

    if "vendors" in sys.argv:
        path = choose_path(sys.argv)
        loaded = load_vendors(path, run_date)
        if loaded.problems != []:
            print_problems(loaded.problems)
            sys.exit(1)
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
        dispatch = read_dispatch(sys.argv[2])
        problems = check_dispatch(dispatch)
        if problems == []:
            print("OK")
        else:
            for problem in problems:
                print(problem)
            sys.exit(1)

    if "send" in sys.argv:
        dispatch = read_dispatch(sys.argv[2])
        loaded = load_vendors("data/vendors.csv", run_date)
        if loaded.problems != []:
            print_problems(loaded.problems)
            sys.exit(1)
        problems = write_plan(dispatch, loaded.vendors, run_date, "outbox")
        if problems != []:
            print("No plan written.")
            for problem in problems:
                print(problem)
            sys.exit(1)
        print("Plan written to outbox/plan.json:", len(loaded.vendors), "entries")
        if "--dry-run" not in sys.argv:
            send_plan(build_entries(dispatch, loaded.vendors))

    if "send-one" in sys.argv:
        dispatch = read_dispatch(sys.argv[2])
        to = read_option(sys.argv, "--to", "")
        settings = read_settings(dict(os.environ))
        client = httpx.Client()
        if "--with-resend" in sys.argv:
            email = send_one_with_resend(settings, dispatch, to)
            print("Sent with the resend package.")
            print("Id:", email.id)
        else:
            result = send_one(client, settings, dispatch, to)
            email = result.email
            print("Status code:", result.status_code)
            print("Id:", email.id)
        print("Status:", get_status(client, settings, email.id).status)

    if "import" in sys.argv:
        loaded = load_vendors(sys.argv[2], run_date)
        for vendor in loaded.vendors:
            print(vendor.first_name + ": accepted")
        print_problems(loaded.problems)
        if loaded.problems != []:
            sys.exit(1)
