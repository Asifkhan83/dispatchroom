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

## Step 2 · Who is newly onboarded, and when do we dispatch?

Expected answers, given before the code: with the run date 2026-11-20, 7 vendors were onboarded in the last 30 days, and 2026-10-21 counts. The next dispatch is the first Monday of the next month: 2026-12-07 for 2026-11-20, and 2027-01-04 for 2026-12-07.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 12 | New piece, `datetime`: `start`, `date(2026, 10, 21) >= start`, `date(2026, 10, 20) >= start`, `run.weekday()` | 1. 2026-10-21  2. True  3. False  4. not sure | `2026-10-21`, `True`, `False`, `4` (Monday is 0, so Friday) | 1–3 yes, 4 no guess |
| 13 | New pieces, `and`, `or`, `int()`, `%`: `int("7") * 2`, `15 % 7`, `"csv" in "vendors.csv" and 3 > 5` | 1. 14  2. 1  3. False | `14`, `1`, `False` | Yes, all three |

## Step 2 · Modify: an exact start date

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 14 | `dispatchroom.py vendors --since 2026-10-01 --run-date 2026-11-20` | 6 | `8`: the 7 from the 30-day window plus Sarah (2026-10-20) | No |

## Step 3 · The 30th of February

Grace Mbeki stood in for Jonas Berg, who is not in my vendors file.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 15 | Grace's `onboarded_on` set to `2026-02-30`, then `dispatchroom.py vendors --since-days 30 --run-date 2026-11-20` | None written | The 5 count lines, then `ValueError: day is out of range for month` in `count_since`, at `day = date.fromisoformat(onboarded)` | No guess |

## Step 3 · Investigate & Modify: a renamed column

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 16 | Copy of `vendors.csv` with `onboarded_on` renamed to `onboarded`, same command | It crashes with a `ValueError`, invalid isoformat string | `ValueError: Invalid isoformat string: 'onboarded'` in `count_since`: the header row was not skipped, so `'onboarded'` reached `fromisoformat` | Yes (function not predicted) |

## Step 4 · Real tests

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 17 | How many tests after the move, one per behavior | 24 | 15: some behaviors have several asserts in one test, like 8 vendors in each group | No |
| 18 | New piece, pytest: `uv run pytest` with one test, `test_main_file_has_24_vendors` | Collects 0 items, all checks passed | `collected 1 item`, a dot for the test, then `1 passed` | No |

## Step 4 · Investigate & Modify: break one expected number

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 19 | `uv run pytest` with `test_main_file_has_24_vendors` expecting 25 | 14 pass, 1 fails, shows `assert 24 == 25` | `1 failed, 14 passed`, `AssertionError: assert 24 == 25`, plus `where 24 = count_vendors('data/vendors.csv')`. Then I put the 24 back: `15 passed` | Yes |

## Step 5 · Is this subject line OK?

My six cases and their answers, decided before the code:

- "Apex Dispatch Rollout Starts Monday": no problems
- "Apex Transit automated dispatch portal opens soon." (50 characters): no problems
- "Apex Transit automated dispatch portal opens Monday" (51 characters): one problem, too long
- an empty subject: one problem, empty
- a subject of only spaces: one problem, empty
- no Subject line at all: one problem, missing

Result: the 6 tests failed first (`ImportError`, no `check_subject` yet), then all passed with my answers unchanged.

## Step 5 · Investigate & Modify: my own cases

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 20 | `Subject:Apex Dispatch` (no space after the colon), expecting no problems | Pass | Passed | Yes |
| 21 | `Subject: Apex Dispatch` on the second line, expecting missing | Pass | Passed | Yes |
| 22 | `subject: Apex Dispatch` in lowercase, expecting missing | Pass | Passed. Later I changed my answer to no problems: see row 25 | Yes |
| 23 | `  Subject: Apex Dispatch` (spaces before), expecting no problems | Pass | Failed: `assert ['missing'] == []`. Fixed in the code with `.strip()`, my answer unchanged | No |

Later cases, added in another session. My predictions for them were not recorded; what happened comes from the commits:

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 24 | Subject of 49 characters, expecting no problems | Not recorded | Passed, no code change | — |
| 25 | `SUBJECT:` in capitals, and my new answer for lowercase `subject:`: no problems | Not recorded | Both failed, then the code was changed to find `Subject:` in any letter case | — |
| 26 | `SuBjEcT:` mixed case, `  SUBJECT:` with spaces before, and spaces after `Subject:`, all expecting no problems | Not recorded | All passed, no code change. 30 tests pass | — |

## Step 6 · The rest of the rules

My five cases and their answers, decided before the code:

- `dispatches/dispatch_01.md`: no problems
- a preview of 91 characters: one problem
- no `{{first_name}}` in the body: one problem
- two links: one problem. A link starting `http://` still counts as a link
- no footer, and no greeting: two problems

Result: the 5 tests failed first (`ImportError`, no `check_dispatch` yet), then all passed with my answers unchanged. `check dispatches/dispatch_01.md` prints `OK`, exit code 0.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 27 | New pieces, list `+` and `sys.exit`: `print(["too long"] + ["missing"])`, `print(len([] + []))`, then `sys.exit(1)` and `print("after exit")` | 1. `['too long', 'missing']`  2. `0`  3. `after exit` is not printed | `['too long', 'missing']`, `0`, nothing after the exit, exit code 1 | Yes, all three |

## Step 6 · Investigate & Modify: a line number beside each problem

My decisions, made before the tests:

- Format: `line 2: preview too long`
- Subject: `line 1: too long`, `line 1: empty`. Preview: `line 2: preview too long`. An extra link: the line it is on, `line 9: more than one link`
- Something missing (subject, preview, greeting, footer) has no line number (option A): `no {{first_name}} greeting`, `footer missing`
- The footer must be the last two lines. Blank lines after it are ok, and a missing sign-off is not its own problem
- A footer in the wrong place points at its first line: `line 8: footer not at the end`

Result: the new tests failed first and then passed, except two that already passed before any code change: missing greeting and footer with no line number, and blank lines after the footer. I changed one answer myself, from `footer not at the end` to `line 8: footer not at the end`. 42 tests pass.

## Step 7 · How long is an emoji?

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 28 | How long is `"👍🏽 Dispatch Portal Update"`: what a reader sees, and what `len()` says | None written | A reader sees 24. `len()` says 25: 👍🏽 is two code points, `0x1f44d` (👍) and `0x1f3fd` (the skin-tone modifier 🏽). In UTF-8 it is 31 bytes | No guess |

My decision: subject and preview length count what Python's `len()` counts. It is in AGENTS.md.

Tests that prove it:

- Subject: `👍🏽 Dispatch Portal Update for the Apex Transit team`. A reader sees 50, `len()` counts 51, so it is `too long`. Claude chose this case; the answer follows from my decision
- Preview: `👍🏽 Automated vendor dispatch and inventory reporting launches this Monday for our partners.` A reader sees 90, `len()` counts 91, so it is `line 2: preview too long`. Claude proposed it, and I approved the answer

Both passed straight away, because the code already used `len()`. 44 tests pass.

My answers in the Check:

- Why was the emoji question mine to decide? Because it changes what counts as too long.
- What if Claude had quietly counted like a reader? Long subjects slip through, and vendors would notice first. Every test would still pass.

## Step 8 · One file per job

Which tests would break when the code moved, and why: not recorded before the move. In the end only the imports at the top of the three test files changed. Each test now imports from its module, for example `from dispatchroom.checks import check_dispatch`. No expected answer changed.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 29 | New pieces, a package with `[project.scripts]` and `main()`: `uv run dispatchroom vendors --run-date 2026-11-20` | It prints the same vendor counts as before | uv built and installed the package first, then printed `Total vendors: 24`, 8 in each group, `Valid consent: 24`, the same as before the move | Yes |

The Check: 44 tests pass. Every command prints the same output, with the same exit codes, as the commit before the move (`5c1c95d`, run in a temporary worktree). `print(` appears only in `commands.py`.

My answers in the Check:

- Why does `checks.py` return a list instead of printing? A test can compare the returned list to the expected answer.
- If vendors came from somewhere other than a CSV file, what changes? Only `vendors.py`, and the others stay the same. Claude added that this is mostly right: `commands.py` still knows about the file, because `choose_path` falls back to `"data/vendors.csv"`, and `count_by_group` in `vendors.py` also has that file name written into it.

## Step 9 · A date that was really text

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 30 | Break it: a test that calls the 30-day function with the run date as the text `"2026-11-20"`, expecting 7 | None written | It crashed in `vendors.py`, line 62: `TypeError: unsupported operand type(s) for -: 'str' and 'datetime.timedelta'` | No guess |
| 31 | New pieces, type hints and pyright: `uv run pyright` | An error on the test line: str is not date | `tests/test_dispatchroom.py:82`: `"Literal['2026-11-20']" is not assignable to "date"`. It also found 3 errors I didn't predict: `"run_date" is possibly unbound` in `commands.py`, lines 36, 47 and 51 | Yes, plus 3 I didn't predict |

Fix the call, not the hint: the test now passes `date.fromisoformat("2026-11-20")` and still expects 7.

My decision on `run_date`: always read it. `main` now reads `--run-date` before checking which command was given, so `run_date` always exists. Every command prints the same as before. The one difference: `check` with a badly written `--run-date` would now crash.

Result: pyright reports 0 errors, and 45 tests pass. AGENTS.md gains: every function has type hints, and pyright must be clean.

The Check: all 63 functions have full hints, and there is no `Any` or `type: ignore`.

My answers in the Check:

- If `count_since_days` counted 30 days after the run date instead of before, would pyright catch it? No, the types are still date and int. Only my test expecting 7 would catch it.
- Why is it useful that pyright finds the text date before the code runs? It finds the mistake before any vendor email goes out. Claude added that pyright also reads code no test runs: no test called `main()`, so pytest could never have found the `run_date` errors.

## Step 10 · A vendor is a thing

My two behaviors, decided before the code:

- `dispatches/dispatch_01.md` has one link, `https://apextransit.example/portal`. My prompt said `dispatch-01.md`, but the file is named with an underscore
- `personalize("Marcus")` puts Marcus where `{{first_name}}` was, and leaves `{{opt_out_url}}` as it is

Result: both tests failed first (`AttributeError: 'str' object has no attribute 'links'` and `... 'personalize'`), then passed. The check tests now call `check_dispatch(Dispatch(text))` and `check_subject(Dispatch(text))`, with every expected answer unchanged. Every command prints the same as before. 47 tests pass, pyright 0 errors.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 32 | New pieces, a dataclass and a class: `print(vendor)` for the first row of `data/vendors.csv` | It shows Vendor with all seven fields and their values | `Vendor(first_name='Marcus', last_name='Chen', company='Swift Freight', email='marcus.chen@example.com', vendor_group='high-volume freight carriers', onboarded_on=datetime.date(2024, 5, 10), consent='vendor agreement')` | Yes |

AGENTS.md gains: pass Vendor and Dispatch objects around, never raw rows or raw text.

The Check: no `row["..."]` anywhere, and the only `row[...]` and `split(",")` are inside `read_vendors`. `print(dispatch)` only shows `<dispatchroom.dispatch.Dispatch object at 0x...>`: a plain class has no readable print like a dataclass. `personalize("Marcus")` gives `Hi Marcus,`, keeps `Opt out: {{opt_out_url}}`, and leaves the original dispatch unchanged.

My answers in the Check:

- Which mistake would pyright catch: `line.split(",")[5]` instead of `[4]`, or `vendor.vendor_grup`? `vendor_grup`, because Vendor has no such field. `[5]` is still a valid index, so it would silently give the date instead of the group.
- What does `onboarded_on: date` do for `count_since`? It can compare real dates, not text. Claude added that the text is turned into a date once, in `read_vendors`, and comparing text with a date would crash with a `TypeError`, as in Step 9.

## Step 11 · Operations sent a messy file

`data/new-vendors.csv`: 8 made-up vendors, written by Claude to fit the lab guide, because the lab's own copy was not in the project. My decision: David's row uses `david.smith@gmail.com`, exactly as the lab guide says, even though it is not `@example.com`. It is only data and is never sent.

My predictions, decided before the code, as tests: accepted Maria, David, Tom, Ines. Rejected Omar, Lena, Kofi, Hana.

Result: both tests failed first (`ImportError: cannot import name 'import_vendors'`), then passed with my answers unchanged. 49 tests pass, pyright 0 errors, and `vendors`, `next-dispatch` and `check` print the same as before.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 33 | New pieces, a Pydantic model, `model_validate` and `try` / `except`: Kofi's row with `onboarded_on` `2026-02-30` | Kofi is rejected because February 30 isn't a real date | `Kofi: rejected, onboarded_on: Input should be a valid date or datetime, day value is outside expected range` | Yes |

AGENTS.md gains: data from outside goes through the model before any code uses it.

The Check: `uv run dispatchroom import data/new-vendors.csv` accepts Maria, David, Tom and Ines, and exits 0. Each rejection names the real problem:

- Omar: `email`, no `@` (`omar.haddad.example.com`)
- Lena: `vendor_group`, `air freight forwarders` is not one of our three
- Kofi: `onboarded_on`, `2026-02-30` is not a real date
- Hana: `consent` is empty

Still wrong for us, but accepted by the model: David (`@gmail.com`, not `@example.com`) and Tom (onboarded `2026-12-01`, after the run date 2026-11-20).

My answers in the Check:

- What does `EmailStr` check? The address shape, not who owns it. It doesn't know we only allow `@example.com`.
- Why can't the model alone reject Tom's date? The model doesn't know the run date. Claude added that the run date comes in from the command line, and my rule says never read today's date inside the logic.

## Step 12 · What the model let through

Which rule can live inside the model, and which cannot: my prediction was not recorded before the code. Claude's answer, after: the `@example.com` rule could live inside the model, because it only needs the email. The date rule cannot, because a model checks each row on its own, and "after the run date" needs a run date that is not in the row. It changes every run and comes in from the command line. Both rules now live in `our_rules(vendor, run_date)`, which runs after the model accepts a row.

My decision: the Step 11 tests keep their answers. They now call `check_model`, the model-only check: accepted Maria, David, Tom, Ines.

My new tests, on run date 2026-11-20:

- accepted: Maria, Ines
- rejected: David, Tom, Omar, Lena, Kofi, Hana (in file order)
- David is rejected for his `email`
- Tom is rejected for `onboarded_on`

Result: the tests failed first (`ImportError: cannot import name 'check_model'`), then all passed. Not decided by me: a vendor onboarded on the run date itself is accepted, the same as in the onboarding counts.

The Check: `uv run dispatchroom import data/new-vendors.csv --run-date 2026-11-20` accepts only Maria and Ines. David: `email: not an @example.com address`. Tom: `onboarded_on: after the run date 2026-11-20`. Omar, Lena, Kofi and Hana keep their Step 11 reasons. 53 tests pass, pyright 0 errors.

My answers in the Check:

- `david.smith@gmail.com` and `maria.lopez@example.com` have the same shape. What makes one wrong? Its meaning: our rule checks the domain, not the model.
- Kofi's `2026-02-30` and Tom's `2026-12-01`: which fails on shape, which on meaning? Kofi fails on shape, Tom fails on meaning. Claude added why: Kofi's date doesn't exist, while Tom's is a good date that is only wrong after this run's date.

## Step 13 · One bad row, 999 good ones

Sort into "stop everything" and "report and carry on" (no file, wrong columns, a bad date in one row, a Gmail address, a dispatch with two links): my sorting was not recorded before the code. What I decided in the prompt: no file and wrong columns stop everything, with one plain sentence and exit 2. Every other problem is reported with its row and field, and the command exits 1.

My test, decided before the code: `data/new-vendors.csv` gives 2 good vendors and 6 problems (run date 2026-11-20). It failed first (`ImportError: cannot import name 'load_vendors'`), then passed. 54 tests pass, pyright 0 errors.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 34 | New pieces, my own exception `StopError`, `raise`, and `sys.exit(2)` in `main`: `uv run dispatchroom import data/missing.csv` | It prints there is no file, and exits 2 | `There is no file at data/missing.csv.`, exit 2, no traceback | Yes |

Also decided by Claude, not by me:

- Row numbers count the header as row 1, so Maria is row 2, as in a spreadsheet
- A row without exactly 7 values is a reported problem, not a stop: `row 2 (Maria), row: has 8 values, not 7`
- `check` on a dispatch file that does not exist also stops with one sentence and exit 2
- `vendors` stops on problems too: with `--run-date 2026-01-01` it reports every vendor onboarded after that date and exits 1, instead of printing counts
- Still a traceback: a badly written `--run-date`, and `check` or `import` with no file name

AGENTS.md gains: report every problem with its row. No traceback for a user's mistake.

The Check: the import on `data/new-vendors.csv` with `--run-date 2026-11-20` prints Maria and Ines as accepted, then the 6 problems with their rows (David row 3 to Hana row 9), and exits 1. A file that does not exist prints `There is no file at data/no-such-file.csv.` and exits 2. None of the 5 `except`s hides an error.

My answers in the Check:

- Why is a missing file a stop, but Hana's empty consent only a problem? A missing file means nothing can be checked. Claude added that Hana's bad row affects only Hana, so the other rows are still worth checking.
- If one bad date among 999 good rows stopped the program, what goes wrong? The other 999 good vendors never get processed. Claude added that you would also only see one problem per run.

## Step 14 · A dry run before any send

You decide first (written after the code, not before): the run date goes in the file as the text `"2026-12-07"`, since JSON has no dates. `{{warehouse_address}}` is filled with `450 Freight Way, Columbus, OH 43215` and `{{opt_out_url}}` with `https://apextransit.example/opt-out`, the values given in the prompt. Both match what the code does.

My tests, decided before the code (run date 2026-12-07): the plan has 24 entries, the first goes to `marcus.chen@example.com` with "Hi Marcus", and a dispatch that fails the check writes no plan. They failed first (`ModuleNotFoundError: No module named 'dispatchroom.plan'`), then passed. 58 tests pass, pyright 0 errors.

What I decided when asked: write the JSON with `json.dumps`, tests use pytest's `tmp_path`, each entry's `text` is the body only (after Subject and Preview), and a failing dispatch also deletes an old `plan.json` (one more test for that).

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 35 | New pieces `json.dumps`, `os.makedirs`, `os.remove`, `os.path.exists`: `uv run dispatchroom send dispatches/dispatch_01.md --dry-run --run-date 2026-12-07` | It prints plan written with 24 entries | `Plan written to outbox/plan.json: 24 entries`, exit 0 | Yes |

Also decided by Claude, not by me:

- `send` without `--dry-run` stops with one sentence and exit 2
- Bad rows in `data/vendors.csv` are reported and no plan is written, exit 1
- The warehouse address and opt-out link are fixed in `plan.py`
- The run date sits once at the top of `plan.json`, not in each entry

The trim: each `text` first started with the blank line that follows the Preview line. I decided to trim it. My test: the first entry's text starts with "Hi Marcus,". It failed first (`AssertionError`, the text began with `'\nHi Marcus,...'`), then passed with `.strip()`, which also removes blank space at the end. 59 tests pass, pyright 0 errors. Running the dry run again printed `Plan written to outbox/plan.json: 24 entries`, and Marcus's text now starts with "Hi Marcus,".

The Check: the dry run printed `Plan written to outbox/plan.json: 24 entries` and exited 0. `python -m json.tool` read `outbox/plan.json` without errors. 24 entries for 24 vendors, same emails in the same order. No `{{` placeholder left.

My answers in the Check:

- The run date is the text `"2026-12-07"` in JSON. What goes wrong if code reads it back unchecked? It stays text, so date comparisons could break. Claude added that a model with a `date` field turns it back into a date and rejects a date like `2026-02-30`.
- Our own code wrote `plan.json`. Why check it again when reading it back? The file could be edited or broken before we read it. Claude added that once it is on disk it is outside data, like `vendors.csv`.

AGENTS.md gains: JSON read from a file is outside data: it goes through a model too.

## Step 15 · Send one email to the practice server

My tests, decided before the code: no environment gives `http://localhost:4000` and `re_practice`; `http://localhost:4000` is allowed; `https://api.resend.com`, `http://localhost.evil.com` and `http://127.0.0.1:4000` are refused; `delivered@resend.dev`, `x@example.com` and `X@EXAMPLE.COM` are allowed; `someone@gmail.com` and `x@example.com.evil.com` are refused; the POST goes to `/emails` with `Bearer re_practice` and from, to, subject, text; a refused send reaches no server. They failed first (`ModuleNotFoundError: No module named 'dispatchroom.send'`), then passed. 70 tests pass, pyright 0 errors.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 36 | New pieces `httpx.Client`, `os.environ`, `response.json()`: `uv run dispatchroom send-one dispatches/dispatch_01.md --to delivered@resend.dev` | Status code 200, an id, and status delivered | `Status code: 200`, `Id: 5a324710-…`, `Status: delivered`, exit 0 | Yes |
| 37 | `uv run dispatchroom send-one dispatches/dispatch_01.md --to someone@gmail.com` | No prediction (Claude ran it when I asked) | `Recipient must be at @example.com or @resend.dev.`, exit 2, nothing sent | n/a |
| 38 | Same with `--to delivered@resend.dev` and `RESEND_API_URL=https://api.resend.com` | No prediction (Claude ran it when I asked) | `Sending works only against localhost.`, exit 2, nothing sent | n/a |

Also decided by Claude, not by me:

- `send-one` sends the raw text: `{{first_name}}` is not filled
- The server's replies go through models (`SentEmail`, `EmailStatus`); a reply without an id or status stops with one sentence
- Refusal messages: `Sending works only against localhost.` and `Recipient must be at @example.com or @resend.dev.`, exit 2

AGENTS.md gains: the key and the address come from the environment. Sending works only against localhost.

### Step 15 · Test sending

The practice server was running. No project files were changed. `RESEND_API_KEY` was not set, so the key was `re_practice`.

| Test | Pass or Fail | What I found |
|---|---|---|
| Send one email to `delivered@resend.dev`, then `curl http://localhost:4000/emails` | Pass | `Status code: 200`, `Id: 34ed4204-…`, `Status: delivered`, exit 0. The server list went from 1 email to 2, and the new one has the same id |
| `--to david.smith@gmail.com` | Pass | `Recipient must be at @example.com or @resend.dev.`, exit 2. The server still had 2 emails: refused before any request |
| `RESEND_API_URL=https://api.resend.com` | Pass | `Sending works only against localhost.`, exit 2. The server still had 2 emails, and the address is checked before the POST, so nothing went to api.resend.com |

My answers in the Check:

- Where does the key come from? The environment, `RESEND_API_KEY`. Claude added that `read_settings` uses `env.get("RESEND_API_KEY", "re_practice")`, so with no key set it uses the practice key.
- Why the environment? So the key stays out of git. Claude added that a key pushed to GitHub stays in the old commits even after it is deleted, and the environment lets me swap a practice key for a real one without changing code.

## Step 16 · When the server says no

What the server sends, asked with `curl`, not through our code:

- POST `/emails` without a subject: `422`, `{"statusCode":422,"name":"validation_error","message":"Missing required field: subject"}`
- GET `/emails/does-not-exist`: `404`, `{"statusCode":404,"name":"not_found","message":"Email not found"}`

Stopping the server: after I stopped it, `send-one` still printed `Status code: 200` and `Status: delivered`. A second copy of the practice server was still listening on port 4000. Claude found it and, when I said yes, stopped both processes. With port 4000 free, `send-one` crashed with a traceback ending in `httpx.ConnectError: [WinError 10061] No connection could be made because the target machine actively refused it`, exit 1. That broke "No traceback for a user's mistake."

My tests, decided before the code (Claude proposed the wording, I said yes):

- A 422 on send shows `The server refused the email: Missing required field: subject`
- A 422 is never retried: exactly 1 request reaches the server
- A 404 on GET status shows `No email with id does-not-exist.`
- No server, on send or on GET status, shows `The practice server is not running. Start it with: npx emulate@0.12.3 start --service resend`
- Any other status, like 500, shows `The server answered 500: Internal error`, with no retry

5 of the 6 failed first. `test_422_is_never_retried` already passed, because nothing retried yet: it guards against a retry added later. The two no-server tests failed with `httpx.ConnectError`. Then all passed. 76 tests pass, pyright 0 errors.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 39 | New piece `except httpx.ConnectError`: `uv run dispatchroom send-one dispatches/dispatch_01.md --to delivered@resend.dev` with no server | No prediction (Claude ran it without asking me first) | `The practice server is not running. Start it with: npx emulate@0.12.3 start --service resend`, exit 2, no traceback | n/a |

Also decided by Claude, not by me:

- The server's error `message` goes through a model (`ServerError`); if the reply is not JSON, the raw text is shown
- Nothing is retried, not even a 5xx
- All these stops exit 2

Not checked yet: the 422 and 404 messages against the real server. Only the fake-server tests cover them.

AGENTS.md gains: handle each status on purpose. Never retry a 4xx.

## Step 17 · Twenty-four at once, five at a time

My level is now 14.8 in AGENTS.md.

My tests, decided before the code (Claude proposed them, I said yes), 24 entries against a fake server:

- One by one: the server sees the 24 addresses in the plan's order
- `--at-once 5`, with later entries answered faster: the results still come back in the plan's order
- `--at-once 5`: never more than 5 in flight, and the peak is exactly 5, so they really overlap
- One by one, 4 entries, latency 0.05: takes at least 0.2 seconds
- One entry gets a 422: its line shows the server's message, the other 23 are still sent

They failed first (`ImportError: cannot import name 'PlanEntry' from 'dispatchroom.plan'`), then passed. 81 tests pass, pyright 0 errors.

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 40 | New pieces `asyncio.Semaphore`, `async with`, `await`, `asyncio.gather`: `uv run dispatchroom send dispatches/dispatch_01.md --run-date 2026-12-07 --latency 0.3` | About 8 seconds | 24 lines in plan order, `Sent 24 of 24 in 9.5 seconds.`, exit 0 | Close: a bit slower |
| 41 | Same with `--at-once 5` | About 2 seconds | 24 lines in plan order, `Sent 24 of 24 in 2.3 seconds.`, exit 0 | Close: a bit slower |

Claude added: both took longer than 24 × 0.3 = 7.2 and 5 rounds × 0.3 = 1.5 because each request also waits for the server's answer. At once is about 4 times faster, not 5, because 24 vendors make 5 rounds and the last round has only 4.

After these two runs each vendor has 2 emails on the practice server.

Also decided by Claude, not by me:

- `send` without `--dry-run` now really sends; before, it stopped with "send only works with --dry-run for now." It still writes `plan.json` first
- The plan is built in memory (`build_entries`, `PlanEntry` model), not read back from `plan.json`
- Output: one line per entry, `<email>: sent <id>` or `<email>: <problem>`, then `Sent X of Y in N seconds.`; exit 1 if any failed
- Without `--at-once`, the send is one by one; `--latency` defaults to 0
- Still a traceback: a badly written `--latency` or `--at-once`

AGENTS.md gains: send with a limit on how many at once.

## Step 18 · The vendor's own library

Added the official `resend` package (2.57.0). `send-one --with-resend` sends through it. resend reads `RESEND_API_URL` once, when it is imported, and falls back to the real `https://api.resend.com`, so our code sets `resend.api_url` and `resend.api_key` from our checked settings, after the localhost guard.

Its first 4 tests reused my Step 15 and 16 answers (same request, both refusals, a 422 once, no server). They failed first (`ModuleNotFoundError: No module named 'dispatchroom.send_resend'`), then passed. 85 tests pass, pyright 0 errors.

What the package's own source shows (`.venv/Lib/site-packages/resend/`):

- Builds the request: `emails/_emails.py:514-520` (POST `/emails`), `request.py:41` (`api_url` + path), `request.py:78-81` (Bearer header), `http_client_requests.py:36-43` (uses `requests`, not httpx)
- Error becomes an exception: no connection turns into `ResendError` with `HttpClientError` and code 500 (`http_client_requests.py:45-48`, `request.py:126-132`); a 4xx or 5xx goes through the table in `exceptions.py:204-226` and is raised at `exceptions.py:261-290`
- Timeout: 30 seconds (`http_client_requests.py:13`)
- Retries: none. `idempotency_key` exists so I can retry safely myself

| # | What ran | My prediction | What happened | Right? |
|---|---|---|---|---|
| 42 | New pieces `resend.Emails.send`, `monkeypatch`: `uv run dispatchroom send-one dispatches/dispatch_01.md --to delivered@resend.dev --with-resend` | An id and status delivered | `Sent with the resend package.`, `Id: 26e8ecdf-…`, `Status: delivered`, exit 0. No status code line: resend does not give it back | Yes |

### Our own retry and an idempotency key

My tests, decided before the code (Claude proposed them, I said yes): no connection, a timeout, or a 429, then 200, is sent on the second try; 503 three times stops after 3 tries with the server's message; no connection three times says the server is not running; a 422 and a 409 are tried once; the waits grow; every try of one email has the same key; the key differs by recipient and repeats for the same one; at once, a 503 is retried and the order is kept. They failed first (`ImportError: cannot import name 'key_for'`), then passed.

One Step 16 answer changed: a 500 was tried once. With the new rule it was tried 3 times and that test failed (`assert 3 == 1`). I decided: a 500 is tried 3 times. The test is now `test_other_status_shows_code_and_message_after_3_tries`. 96 tests pass, pyright 0 errors.

Proof against the server with `curl`, key `proof-step-18-a` (97 emails before):

| Send | Answer | Emails on the server |
|---|---|---|
| 1st, subject "Key proof" | `200`, id `8172bcba-…` | 98 |
| 2nd, same key, same email | `200`, the same id `8172bcba-…` | 98: no second email |
| 3rd, same key, subject "Another subject" | `409`, `invalid_idempotent_request`, "The idempotency key was used with a different request" | 98 |

After that, my own commits (Claude did not write these):

- `--with-resend` retries too: no connection, a timeout, a 429 or a 5xx, at most 3 tries, with the same idempotency key as the httpx path. After 3 timeouts it says `The server did not answer in time.`
- One test per status: 500 to 599 retried; 400, 401, 403, 404, 408, 410, 413, 415, 418 and 499 tried once
- Retry only 429 and 500 to 599: a 600 and above is tried once, in both versions
- 145 tests pass

Also decided by Claude, not by me:

- The key is a `hashlib.sha256` of the subject, the text and the recipient (64 characters)
- The waits are 1 second, then 2 seconds; tests pass tiny waits
- After 3 timeouts: `The server did not answer in time.`
- The test of a 500 and the no-server test use 0-second waits, so the tests stay fast. Neither answer changed
- New pieces `hashlib.sha256` and `httpx.TimeoutException` were not run for a prediction

AGENTS.md gains: retry only what can succeed later, and every send has an idempotency key.
