from datetime import date

from dispatchroom.vendors import check_model, import_vendors


def test_new_vendors_accepts_maria_david_tom_ines() -> None:
    accepted = []
    for result in check_model("data/new-vendors.csv"):
        if result.accepted:
            accepted = accepted + [result.first_name]
    assert accepted == ["Maria", "David", "Tom", "Ines"]


def test_new_vendors_rejects_omar_lena_kofi_hana() -> None:
    rejected = []
    for result in check_model("data/new-vendors.csv"):
        if not result.accepted:
            rejected = rejected + [result.first_name]
    assert rejected == ["Omar", "Lena", "Kofi", "Hana"]


def test_import_on_2026_11_20_accepts_only_maria_and_ines() -> None:
    accepted = []
    for result in import_vendors("data/new-vendors.csv", date(2026, 11, 20)):
        if result.accepted:
            accepted = accepted + [result.first_name]
    assert accepted == ["Maria", "Ines"]


def test_import_on_2026_11_20_rejects_david_tom_omar_lena_kofi_hana() -> None:
    rejected = []
    for result in import_vendors("data/new-vendors.csv", date(2026, 11, 20)):
        if not result.accepted:
            rejected = rejected + [result.first_name]
    assert rejected == ["David", "Tom", "Omar", "Lena", "Kofi", "Hana"]


def test_import_rejects_david_for_his_email() -> None:
    for result in import_vendors("data/new-vendors.csv", date(2026, 11, 20)):
        if result.first_name == "David":
            assert result.reason.split(":")[0] == "email"


def test_import_rejects_tom_for_onboarding_after_the_run_date() -> None:
    for result in import_vendors("data/new-vendors.csv", date(2026, 11, 20)):
        if result.first_name == "Tom":
            assert result.reason.split(":")[0] == "onboarded_on"
