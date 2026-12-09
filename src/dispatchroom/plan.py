import json
import os
from datetime import date

from pydantic import BaseModel

from dispatchroom.checks import check_dispatch
from dispatchroom.dispatch import Dispatch
from dispatchroom.vendors import Vendor

WAREHOUSE_ADDRESS = "450 Freight Way, Columbus, OH 43215"
OPT_OUT_URL = "https://apextransit.example/opt-out"


def fill(dispatch: Dispatch, vendor: Vendor) -> Dispatch:
    text = dispatch.personalize(vendor.first_name).text
    text = text.replace("{{warehouse_address}}", WAREHOUSE_ADDRESS)
    text = text.replace("{{opt_out_url}}", OPT_OUT_URL)
    return Dispatch(text)


class PlanEntry(BaseModel):
    to: str
    subject: str
    text: str


def build_entries(dispatch: Dispatch, vendors: list[Vendor]) -> list[PlanEntry]:
    entries: list[PlanEntry] = []
    for vendor in vendors:
        entries = entries + [PlanEntry.model_validate(plan_entry(dispatch, vendor))]
    return entries


def plan_entry(dispatch: Dispatch, vendor: Vendor) -> dict[str, str]:
    filled = fill(dispatch, vendor)
    return {"to": vendor.email, "subject": filled.subject, "text": filled.body.strip()}


def write_plan(dispatch: Dispatch, vendors: list[Vendor], run_date: date, folder: str) -> list[str]:
    path = os.path.join(folder, "plan.json")
    problems = check_dispatch(dispatch)
    if problems != []:
        if os.path.exists(path):
            os.remove(path)
        return problems
    entries = []
    for vendor in vendors:
        entries = entries + [plan_entry(dispatch, vendor)]
    plan = {"run_date": str(run_date), "entries": entries}
    os.makedirs(folder, exist_ok=True)
    file = open(path, "w", encoding="utf-8")
    file.write(json.dumps(plan, indent=2, ensure_ascii=False))
    file.close()
    return []
