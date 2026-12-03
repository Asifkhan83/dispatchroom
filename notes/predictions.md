# My predictions

I write each prediction before the run, and never change it afterwards.

## Step 1 · Count your vendors

Expected answers, written before the code: 24 vendors in total, and 8 in each of the three vendor groups.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 1 | `checks.py` with placeholder functions | The first assert fails, so it never prints "All checks passed." | `AssertionError` on line 3, no "All checks passed." | Yes |
| 2 | Idea 1, functions: `first_vendor` on two lists | Swift Freight and City LTL Logistics | `Swift Freight`, `City LTL Logistics` | Yes |
| 3 | Idea 2, assert: two checks on `first_vendor` | Prints "Check 1 passed." then stops at the second assert | `Check 1 passed.`, then `AssertionError` on line 10 | Yes |
| 4 | Idea 3, reading a file: print `lines[0]` and `lines[1]` | The header line and the first vendor row | Header and Marcus Chen's row, each with a blank line after | Yes (blank lines were a surprise) |
| 5 | Idea 4, for loop with if: `count` and `packaging` | 1. 25  2. not sure | `25` and `8` | 1 yes, 2 no guess |
| 6 | Idea 5, dictionaries: `groups["local LTL couriers"]` and `groups` | 1. 4  2. not sure | `4` and `{'local LTL couriers': 4, 'packaging supply vendors': 8}` | 1 yes, 2 no guess |
| 7 | Ideas 6 and 7, import and sys.argv: `idea6_argv.py vendors` | vendors, then You asked for the vendor count. | `vendors`, then `You asked for the vendor count.` | Yes |
| 8 | Real `dispatchroom.py`: `checks.py`, then `dispatchroom.py vendors` | 1. All checks passed  2. 25 lines | `All checks passed.`, then 4 lines: `Total vendors: 24` and one line per group, each 8 | 1 yes, 2 no |
| 9 | Investigate: `repr(lines[1])` and `lines[1].split(",")` | 1. string  2. list | A string in quotes ending in `\n`, then a list of 7 strings (last one `'vendor agreement\n'`) | Yes, both |
| 10 | Investigate: `count_vendors` on a copy that ends with an empty line | It stops with an error at the split line | `IndexError: list index out of range` at `dispatchroom.py` line 14, `group = line.split(",")[4]` | Yes |

## Step 1 · Modify: valid consent

Valid consent values (my decision): `vendor agreement`, `opted in`, `trade show`.
Expected answer, written before the code: 24 vendors have a valid consent value.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 11 | `checks.py` and `dispatchroom.py vendors` with `count_valid_consent` | 1. All checks passed  2. 24 | `All checks passed.`, then 5 lines: the 4 from before plus `Valid consent: 24` | 1 yes, 2 the new number yes |
