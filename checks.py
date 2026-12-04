from datetime import date
from dispatchroom import count_vendors, count_by_group, count_valid_consent, choose_path, empty_groups
from dispatchroom import count_since_days, next_dispatch, count_since

assert count_vendors("data/vendors.csv") == 24

groups = count_by_group("data/vendors.csv")
assert groups["high-volume freight carriers"] == 8
assert groups["local LTL couriers"] == 8
assert groups["packaging supply vendors"] == 8

assert count_valid_consent("data/vendors.csv") == 24

# No path given: use the default file.
assert choose_path(["dispatchroom.py", "vendors"]) == "data/vendors.csv"

# Path given after "vendors": use that file.
assert choose_path(["dispatchroom.py", "vendors", "data/six_vendors.csv"]) == "data/six_vendors.csv"

# The 6-row file: total 6, 2 per group, valid consent 6.
assert count_vendors("data/six_vendors.csv") == 6

six_groups = count_by_group("data/six_vendors.csv")
assert six_groups["high-volume freight carriers"] == 2
assert six_groups["local LTL couriers"] == 2
assert six_groups["packaging supply vendors"] == 2

assert count_valid_consent("data/six_vendors.csv") == 6

# A file with only one group: the missing groups still show 0.
one_groups = count_by_group("data/one_group_vendors.csv")
assert one_groups["high-volume freight carriers"] == 6
assert one_groups["local LTL couriers"] == 0
assert one_groups["packaging supply vendors"] == 0

# Group names come from the main CSV, each starting at 0.
start = empty_groups("data/vendors.csv")
assert len(start) == 3
assert start["high-volume freight carriers"] == 0
assert start["local LTL couriers"] == 0
assert start["packaging supply vendors"] == 0

# Options after "vendors" are not a file path.
assert choose_path(["dispatchroom.py", "vendors", "--since-days", "30"]) == "data/vendors.csv"

# Run date 2026-11-20: 7 vendors onboarded in the last 30 days.
# 2026-10-21 counts, 2026-10-20 does not.
assert count_since_days("data/vendors.csv", date(2026, 11, 20), 30) == 7

# An exact start date: onboarded from 2026-10-01 to the run date 2026-11-20.
assert count_since("data/vendors.csv", date(2026, 10, 1), date(2026, 11, 20)) == 6

# Next dispatch: the first Monday of the next month.
assert next_dispatch(date(2026, 11, 20)) == date(2026, 12, 7)
assert next_dispatch(date(2026, 12, 7)) == date(2027, 1, 4)

print("All checks passed.")
