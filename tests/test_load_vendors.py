from datetime import date

from dispatchroom.vendors import load_vendors


def test_new_vendors_gives_2_good_vendors_and_6_problems() -> None:
    loaded = load_vendors("data/new-vendors.csv", date(2026, 11, 20))
    assert len(loaded.vendors) == 2
    assert len(loaded.problems) == 6
