import json
import os
from datetime import date
from pathlib import Path

from dispatchroom.dispatch import Dispatch, read_dispatch
from dispatchroom.plan import write_plan
from dispatchroom.vendors import load_vendors

RUN_DATE = date(2026, 12, 7)

BAD_DISPATCH = """Subject: Apex Dispatch Rollout Starts Monday
Preview: Automated vendor dispatch launches Monday for all partners.

Hi there,

[Open Dispatch Portal](https://apextransit.example/portal)

Best regards,
The Apex Transit Solutions Operations Team

You're getting this because you are an active partner with Apex Transit Solutions.
Apex Transit Solutions, {{warehouse_address}} · Opt out: {{opt_out_url}}
"""


def write_sample_plan(folder: Path) -> list[dict[str, str]]:
    dispatch = read_dispatch("dispatches/dispatch_01.md")
    vendors = load_vendors("data/vendors.csv", RUN_DATE).vendors
    write_plan(dispatch, vendors, RUN_DATE, str(folder))
    plan = json.loads(open(os.path.join(folder, "plan.json"), encoding="utf-8").read())
    return plan["entries"]


def test_dry_run_plan_has_24_entries(tmp_path: Path) -> None:
    assert len(write_sample_plan(tmp_path)) == 24


def test_first_entry_goes_to_marcus_with_hi_marcus(tmp_path: Path) -> None:
    first = write_sample_plan(tmp_path)[0]
    assert first["to"] == "marcus.chen@example.com"
    assert "Hi Marcus" in first["text"]


def test_entry_text_starts_with_the_greeting(tmp_path: Path) -> None:
    first = write_sample_plan(tmp_path)[0]
    assert first["text"].startswith("Hi Marcus,")


def test_dispatch_that_fails_the_check_writes_no_plan(tmp_path: Path) -> None:
    vendors = load_vendors("data/vendors.csv", RUN_DATE).vendors
    write_plan(Dispatch(BAD_DISPATCH), vendors, RUN_DATE, str(tmp_path))
    assert not os.path.exists(os.path.join(tmp_path, "plan.json"))


def test_dispatch_that_fails_the_check_removes_an_old_plan(tmp_path: Path) -> None:
    old = open(os.path.join(tmp_path, "plan.json"), "w", encoding="utf-8")
    old.write("old plan")
    old.close()
    vendors = load_vendors("data/vendors.csv", RUN_DATE).vendors
    write_plan(Dispatch(BAD_DISPATCH), vendors, RUN_DATE, str(tmp_path))
    assert not os.path.exists(os.path.join(tmp_path, "plan.json"))
