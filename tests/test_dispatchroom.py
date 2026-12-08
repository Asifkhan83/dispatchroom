from datetime import date

from dispatchroom.vendors import count_vendors, count_by_group, count_valid_consent, empty_groups
from dispatchroom.vendors import count_since_days, next_dispatch, count_since
from dispatchroom.commands import choose_path


def test_main_file_has_24_vendors() -> None:
    assert count_vendors("data/vendors.csv") == 24


def test_main_file_has_8_vendors_in_each_group() -> None:
    groups = count_by_group("data/vendors.csv")
    assert groups["high-volume freight carriers"] == 8
    assert groups["local LTL couriers"] == 8
    assert groups["packaging supply vendors"] == 8


def test_main_file_has_24_vendors_with_valid_consent() -> None:
    assert count_valid_consent("data/vendors.csv") == 24


def test_no_path_uses_the_main_file() -> None:
    assert choose_path(["dispatchroom.py", "vendors"]) == "data/vendors.csv"


def test_path_after_vendors_is_used() -> None:
    assert choose_path(["dispatchroom.py", "vendors", "data/six_vendors.csv"]) == "data/six_vendors.csv"


def test_options_after_vendors_are_not_a_path() -> None:
    assert choose_path(["dispatchroom.py", "vendors", "--since-days", "30"]) == "data/vendors.csv"


def test_six_row_file_has_6_vendors() -> None:
    assert count_vendors("data/six_vendors.csv") == 6


def test_six_row_file_has_2_vendors_in_each_group() -> None:
    groups = count_by_group("data/six_vendors.csv")
    assert groups["high-volume freight carriers"] == 2
    assert groups["local LTL couriers"] == 2
    assert groups["packaging supply vendors"] == 2


def test_six_row_file_has_6_vendors_with_valid_consent() -> None:
    assert count_valid_consent("data/six_vendors.csv") == 6


def test_missing_groups_show_0() -> None:
    groups = count_by_group("data/one_group_vendors.csv")
    assert groups["high-volume freight carriers"] == 6
    assert groups["local LTL couriers"] == 0
    assert groups["packaging supply vendors"] == 0


def test_group_names_come_from_main_file_starting_at_0() -> None:
    start = empty_groups("data/vendors.csv")
    assert len(start) == 3
    assert start["high-volume freight carriers"] == 0
    assert start["local LTL couriers"] == 0
    assert start["packaging supply vendors"] == 0


def test_7_vendors_onboarded_in_last_30_days_and_21_october_counts() -> None:
    assert count_since_days("data/vendors.csv", date(2026, 11, 20), 30) == 7


def test_8_vendors_onboarded_since_an_exact_date() -> None:
    assert count_since("data/vendors.csv", date(2026, 10, 1), date(2026, 11, 20)) == 8


def test_next_dispatch_is_first_monday_of_next_month() -> None:
    assert next_dispatch(date(2026, 11, 20)) == date(2026, 12, 7)


def test_next_dispatch_after_december_is_in_january_of_next_year() -> None:
    assert next_dispatch(date(2026, 12, 7)) == date(2027, 1, 4)


def test_30_day_count_with_run_date_as_text() -> None:
    assert count_since_days("data/vendors.csv", date.fromisoformat("2026-11-20"), 30) == 7
