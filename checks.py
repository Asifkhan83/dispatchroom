from dispatchroom import count_vendors, count_by_group, count_valid_consent

assert count_vendors("data/vendors.csv") == 24

groups = count_by_group("data/vendors.csv")
assert groups["high-volume freight carriers"] == 8
assert groups["local LTL couriers"] == 8
assert groups["packaging supply vendors"] == 8

assert count_valid_consent("data/vendors.csv") == 24

print("All checks passed.")
