from dispatchroom.vendors import import_vendors


def test_new_vendors_accepts_maria_david_tom_ines() -> None:
    accepted = []
    for result in import_vendors("data/new-vendors.csv"):
        if result.accepted:
            accepted = accepted + [result.first_name]
    assert accepted == ["Maria", "David", "Tom", "Ines"]


def test_new_vendors_rejects_omar_lena_kofi_hana() -> None:
    rejected = []
    for result in import_vendors("data/new-vendors.csv"):
        if not result.accepted:
            rejected = rejected + [result.first_name]
    assert rejected == ["Omar", "Lena", "Kofi", "Hana"]
