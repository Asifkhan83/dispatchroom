from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError

from dispatchroom.errors import StopError


class Vendor(BaseModel):
    first_name: str
    last_name: str
    company: str
    email: EmailStr
    vendor_group: Literal[
        "high-volume freight carriers",
        "local LTL couriers",
        "packaging supply vendors",
    ]
    onboarded_on: date
    consent: str = Field(min_length=1)


COLUMNS = "first_name,last_name,company,email,vendor_group,onboarded_on,consent"


@dataclass
class RowResult:
    first_name: str
    accepted: bool
    reason: str


@dataclass
class Problem:
    row: int
    first_name: str
    field: str
    message: str


@dataclass
class Loaded:
    vendors: list[Vendor]
    problems: list[Problem]


def read_lines(path: str) -> list[str]:
    try:
        file = open(path, encoding="utf-8")
    except FileNotFoundError:
        raise StopError("There is no file at " + path + ".")
    lines = file.readlines()
    file.close()
    return lines


def read_rows(path: str) -> list[list[str]]:
    lines = read_lines(path)
    if len(lines) == 0 or lines[0].strip() != COLUMNS:
        raise StopError(path + " has the wrong columns. Its first line must be " + COLUMNS)
    rows = []
    for line in lines[1:]:
        if line.strip() != "":
            rows = rows + [line.strip().split(",")]
    return rows


def to_vendor(row: list[str]) -> Vendor:
    return Vendor.model_validate({
        "first_name": row[0],
        "last_name": row[1],
        "company": row[2],
        "email": row[3],
        "vendor_group": row[4],
        "onboarded_on": row[5],
        "consent": row[6],
    })


def reason_for(error: ValidationError) -> str:
    reasons = []
    for problem in error.errors():
        reasons = reasons + [str(problem["loc"][0]) + ": " + problem["msg"]]
    return "; ".join(reasons)


def read_vendors(path: str) -> list[Vendor]:
    vendors = []
    for row in read_rows(path):
        vendors = vendors + [to_vendor(row)]
    return vendors


def check_model(path: str) -> list[RowResult]:
    results = []
    for row in read_rows(path):
        try:
            to_vendor(row)
            results = results + [RowResult(row[0], True, "")]
        except ValidationError as error:
            results = results + [RowResult(row[0], False, reason_for(error))]
    return results


def our_rules(vendor: Vendor, number: int, run_date: date) -> list[Problem]:
    problems = []
    if vendor.email.split("@")[1].lower() != "example.com":
        problems = problems + [Problem(number, vendor.first_name, "email", "not an @example.com address")]
    if vendor.onboarded_on > run_date:
        problems = problems + [Problem(number, vendor.first_name, "onboarded_on", "after the run date " + str(run_date))]
    return problems


def row_problems(row: list[str], number: int, run_date: date) -> list[Problem]:
    if len(row) != 7:
        return [Problem(number, row[0], "row", "has " + str(len(row)) + " values, not 7")]
    try:
        vendor = to_vendor(row)
    except ValidationError as error:
        problems = []
        for detail in error.errors():
            problems = problems + [Problem(number, row[0], str(detail["loc"][0]), detail["msg"])]
        return problems
    return our_rules(vendor, number, run_date)


def load_vendors(path: str, run_date: date) -> Loaded:
    vendors = []
    problems = []
    number = 1
    for row in read_rows(path):
        number = number + 1
        found = row_problems(row, number, run_date)
        if found == []:
            vendors = vendors + [to_vendor(row)]
        else:
            problems = problems + found
    return Loaded(vendors, problems)


def import_vendors(path: str, run_date: date) -> list[RowResult]:
    results = []
    number = 1
    for row in read_rows(path):
        number = number + 1
        reasons = []
        for problem in row_problems(row, number, run_date):
            reasons = reasons + [problem.field + ": " + problem.message]
        results = results + [RowResult(row[0], reasons == [], "; ".join(reasons))]
    return results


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
