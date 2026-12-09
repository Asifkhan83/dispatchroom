Python with Claude Code · Chapters 13 to 15 of The AI Agent Factory

# DispatchRoom Lab

You build **DispatchRoom**, a small Python tool for a logistics and warehouse email automation system, from an empty folder. It counts vendor contacts, checks a dispatch email before it goes out, and sends it to a practice mail server. Each step brings in **one** new idea, when the project needs it. At the end, DispatchRoom moves into the Logistics and Warehouse Email Automation Studio you already built and checks its emails with code.

27 steps, 0 to 26 · Python only · you write the prompts · tests first · no real emails are sent

## Before you start

1. **Claude Code**, as in the Logistics and Warehouse Email Automation Studio.
2. **uv**, which installs Python and runs it. Check with `uv --version`, or install it from `docs.astral.sh/uv`.
3. **Git** and a **GitHub** account. Install the GitHub command line, `gh`, and sign in yourself with `gh auth login`.
4. An empty folder called `dispatchroom`, with Claude Code open in it.
5. A file `notes/predictions.md`. You write each prediction there **before** the run, and never change it afterwards.

#### How every step works: PRIMM-AI+, from 13.1

1. **1 · PREDICT** — **You decide first**: The answers you expect, in your predictions file.
2. **2 · MAKE** — **Your own prompt**: It must say what the box lists. Open the sample after.
3. **3 · RUN** — **Claude runs it**: Compare the output with your prediction.
4. **4 · INVESTIGATE** — **Read the new code**: Claude asks you to predict each new piece. Then ask "what does line N do?"
5. **5 · MODIFY** — **Change one thing**: Predict again, run again.
6. **6 · CHECK** — **Fresh session**: `/exit`, `claude`, paste the check.

**Claude writes only what you have learned.** Step 0 puts your lesson number in `AGENTS.md`, and each step tells you when to raise it. If Claude needs something new, it stops and names it. You decide.

**Red prompts** break something on purpose. Paste those exactly. **Yellow** marks the answers you decided: replace them with yours.

## Practice files

Made-up data for the whole lab. Each step says when to add one, and where to put it:

- `vendors.csv`: 24 made-up vendor contacts, three groups (`high-volume freight carriers`, `local LTL couriers`, `packaging supply vendors`). Step 1.
- `dispatch-01.md`: One dispatch email that follows every rule. Step 5.
- `dispatch-rules.md`: The five rules a dispatch email must follow. Step 5.
- `new-vendors.csv`: Eight new vendor contacts, some of them wrong. Step 11.

#### Your project at the end

```text
dispatchroom/
├── AGENTS.md            the rules, one more per step
├── CLAUDE.md            one line: @AGENTS.md
├── REVIEW.md            what a reviewer checks
├── data/                vendors, new vendor sign-ups
├── dispatches/  docs/   a dispatch email, and its rules
├── src/dispatchroom/    one module per job
├── tests/               every behavior, as a test
├── notes/predictions.md your predictions
└── .github/             checks, template, owners
```

---

## Step 0 · The base

An empty folder that knows its rules, on GitHub from the first minute.

### 0. An empty folder that knows its rules

Start a Python project, give it a rules file, and save it on GitHub.

- [x] Done

**The problem.** Claude starts every session knowing nothing about your project. A rules file tells it, every time. GitHub keeps every step safe, and lets your reviewer see your work.

**You decide first.** Confirm the name of your logistics operation and who the automated emails are for. Apex Transit Solutions' automated vendor dispatch and inventory reporting system is the sample. Write it in `notes/predictions.md`.

#### Write your own prompt. It must say

- a Python project with `uv`, Python 3.12 or newer
- `AGENTS.md` with your project's rules, and a `CLAUDE.md` that only imports it
- `How I learn`: how far you have read, that Claude uses only that, and that it asks you to predict anything new
- git, and a new public GitHub repository

#### Sample prompt

```text
Set up a Python project called DispatchRoom in this folder, with uv and Python 3.12 or newer.
Write AGENTS.md with these rules, and a CLAUDE.md that only imports it:
- DispatchRoom is a command-line tool for Apex Transit Solutions' automated vendor dispatch and inventory reporting system. It reads vendor contacts, checks a dispatch email, and sends it to a practice mail server.
- Use uv for everything.
- Never use a real person's email address. Use @example.com, and @resend.dev for practice sends.
- Commit and push after every step.
Add a section called How I learn:
- I am new to Python. I want to start it from chapter 13.1 of https://agentfactory.panaversity.org/building-ai-workers/programming-fundamentals/ and I update this number as I learn.
- Write only with what I have learned. If something new would really help, stop and tell me its name in one line. I decide.
- When the code uses something new, show me that piece first and ask me to predict what it does. Stay quiet while I guess. Then run it, and explain a line only when I ask.
Then start git, and push to a new public GitHub repository called dispatchroom.
```

#### Investigate

1. Open `pyproject.toml`. Which line sets the Python version?
2. Ask: "What does `uv run` do that plain `python` does not?"
3. Ask: "What does a team member get if they clone this repository now?"

#### Modify

Ask Claude to add one more rule of your own to `AGENTS.md`. Commit and push.

#### Check (New session: `/exit`, then `claude`, then paste)

```text
Check my base project. Don't change any files.
1. Without opening any file, list the rules you follow here and name the file they came from.
2. Run uv run python --version, git log --oneline and git remote -v.
3. Run gh repo view --json url,visibility.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why the rules live in a file, and why we push from the first step.
```

**You'll know it worked when:** The fresh session lists your rules and names `AGENTS.md` without opening it, and your repository is on GitHub.

**`AGENTS.md` gains:** The rules in your prompt, plus your own.

---

## Part A · Steps 1 to 7 · Chapter 13: Read and check

Read a file, work with dates, read an error, and write tests before the code. Everything stays in one file.

### 1. Count your vendors

Read a CSV file, with the expected answers written before the code.

- [x] Done

**Before you start.** Put `vendors.csv` in a folder called `data` inside your project.

**Your level.** Tell Claude: "I have now completed up to 13.8. Update How I learn in AGENTS.md."

**The problem.** Your vendor contacts live in a file. Before DispatchRoom can do anything, it has to read them.

**You decide first.** Open the file and count: how many vendor contacts in total, and how many in each vendor group? Write the numbers in `notes/predictions.md`. They become your first checks.

#### Sample prompt

```text
DispatchRoom's first job: count the vendor contacts in data/vendors.csv.
First write my expected answers as assert lines in checks.py that call my functions, and show me them failing: 24 in total, and 8 in each of the three vendor groups.
Then write dispatchroom.py so that uv run dispatchroom.py vendors prints the total and one line per vendor group, and the checks pass.
Add to AGENTS.md: behaviors first. I give the expected answers, you write them as checks, show them failing, then write the code.
```

#### Investigate

1. Find the line that opens the file. Ask why it names an encoding.
2. Ask Claude to print one row as Python sees it. Is it a list or a dictionary?
3. Predict what happens if the file ends with an empty line. Try it on a copy.

#### Modify

Ask for one more line: how many vendors have a valid consent value. Give the expected number first.

#### Check

```text
Test my vendor count. Don't change any project files.
1. Run uv run python checks.py and uv run dispatchroom.py vendors.
2. Count the rows and the vendor groups in data/vendors.csv yourself with a command, without DispatchRoom's code. Do the numbers agree?
3. Make a copy with only 6 rows, outside the project, and run the count on it. Does it say 6?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why I wrote the expected numbers before the code.
```

**`AGENTS.md` gains:** Behaviors first: I give the expected answers, you write them as checks, show them failing, then write the code.

---

### 2. Who is newly onboarded, and when do we dispatch?

Turn text into dates, compare them, and keep "today" out of the logic.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 13.9. Update How I learn in AGENTS.md."

**The problem.** Each rollout summary highlights vendors onboarded in the last 30 days, and the monthly inventory dispatch goes out on the first Monday of each month.

**You decide first.** Use the run date `2026-11-20`. Does "the last 30 days" include a vendor onboarded on `2026-10-21`? Decide, then count by hand. Then work out the first Monday of December 2026, and the dispatch after that. Write it in `notes/predictions.md`.

#### Sample prompt

```text
Add dates. Checks first:
- with the run date 2026-11-20, 7 vendors were onboarded in the last 30 days. Someone onboarded on 2026-10-21 counts.
- the next dispatch is the first Monday of the next month: 2026-12-07 for the run date 2026-11-20, and 2027-01-04 for 2026-12-07.
Add the commands vendors --since-days 30 and next-dispatch, both with an optional --run-date. Only the command line may read today's date.
Add to AGENTS.md: never read today's date inside the logic. Pass the run date in.
```

#### Investigate

1. Find where today's date is read. Is it in one place only?
2. Ask: "Would comparing the text `2026-10-21` work too? When would it break?"
3. Find the line that decides whether 21 October counts.

#### Modify

Ask for `--since 2026-10-01`, an exact date instead of a number of days. Check first.

#### Check

```text
Test the dates in DispatchRoom. Don't change any files.
1. Run uv run python checks.py.
2. Work out the first Monday of the next month for the run dates 2026-11-20, 2026-12-07 and 2026-12-31 with Python's datetime, without DispatchRoom's code, and compare.
3. Count who was onboarded from 2026-10-21 to 2026-11-20 with a command, and compare with DispatchRoom.
4. Find every place that reads today's date.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why the run date is passed in.
```

**`AGENTS.md` gains:** Never read today's date inside the logic. Pass the run date in.

---

### 3. The 30th of February

Read a Python error from the bottom up, before anyone changes code.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 13.10. Update How I learn in AGENTS.md."

**The problem.** Someone retyped a vendor's onboarding date by hand: `2026-02-30`. That day does not exist.

**You decide first.** Will DispatchRoom crash? If so, what will the last line of the error say, and which of your functions will it name? Write it in `notes/predictions.md`.

#### Break it (Paste this exactly)

```text
In data/vendors.csv, change Jonas Berg's onboarded_on to 2026-02-30, as if someone retyped it by hand.
Then run uv run dispatchroom.py vendors --since-days 30 --run-date 2026-11-20.
Don't fix or explain anything. Show me the full error, exactly as printed.
```

#### Then, after you read it

```text
Explain the error in three lines: what happened, where in our code, and why.
Then fix the data, not the code: put back Jonas's real date from git. Run the checks again.
Add to AGENTS.md: when something breaks, show me the full error before changing anything.
```

#### Investigate & Modify

1. Which line of the error told you the most? Ask: "Why fix the data and not the code this time?"
2. In a copy of the file, rename the column `onboarded_on` to `onboarded`. Predict the error, run it, and read it bottom up.

#### Check

```text
Check my fix. Don't change any files.
1. Check every onboarded_on in data/vendors.csv with a command: is each one a real calendar date?
2. Run uv run python checks.py and uv run dispatchroom.py vendors.
3. Run git status and git log -1 --stat. Is the data back to what git had, and is the new rule committed?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about where to start reading a Python error.
```

**`AGENTS.md` gains:** When something breaks, show me the full error before changing anything.

---

### 4. Real tests

Turn your checks into tests that report every result.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 13.11. Update How I learn in AGENTS.md."

**You decide first.** Predict how many tests you will have after the move, one per behavior. Write it in `notes/predictions.md`.

#### Sample prompt

```text
Move the checks into pytest: one test per behavior, each named for the behavior it checks. Delete checks.py, run the tests, and update AGENTS.md to say the checks are now tests.
```

#### Investigate & Modify

1. Read the test names only. Do they tell you what DispatchRoom does? Ask: "What does pytest show that `checks.py` did not?"
2. Break one expected number on purpose. Predict pytest's message, run it, then put it back.

#### Check

```text
Check the tests. Don't change any files.
1. Run uv run pytest.
2. Compare the tests with git show HEAD~1:checks.py. Is every old assert still tested, with the same expected answer?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why one test per behavior.
```

---

### 5. Is this subject line OK?

Write tests first for a new rule, with answers only you decide.

- [x] Done

**Before you start.** Put `dispatch-01.md` into a folder called `dispatches`, and `dispatch-rules.md` into `docs`. Ask Claude to commit them.

**Your level.** Tell Claude: "I have now completed up to 13.11. Update How I learn in AGENTS.md."

**You decide first.** Write six dispatch subject lines and what the check should say for each. Include an empty subject, one of exactly 50 characters, one of 51, and a dispatch with no `Subject` line. Write it in `notes/predictions.md`.

#### Sample prompt

```text
Tests first for check_subject(dispatch_text), which returns a list of problems, empty when the subject is fine. My cases:
- "Apex Dispatch Rollout Starts Monday": no problems
- "Apex Transit automated dispatch portal opens soon." (50 characters): no problems
- "Apex Transit automated dispatch portal opens Monday" (51 characters): one problem, too long
- an empty subject: one problem, empty
- a subject of only spaces: one problem, empty
- no Subject line at all: one problem, missing
Show the tests failing first. Then make them pass, and never change my answers. If you think one is wrong, stop and tell me.
Add to AGENTS.md: I decide the test cases and their answers. Never change an expected answer to make a test pass.
```

#### Investigate & Modify

1. Ask: "If `check_subject` always returned an empty list, which tests would still pass?" and "What does green prove here, and what does it not?"
2. Find the number `50`. How many places hold it?
3. Add two cases of your own, one you think the code will fail. Were you right?

#### Check

```text
Test my tests. Don't change any project files.
1. Run uv run pytest.
2. Read git log -p for the subject tests. Did any expected answer change after the code was written?
3. In a temporary copy, make check_subject always return an empty list, run the tests there, and count the failures.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about who owns the expected answers, and what green does not prove.
```

**`AGENTS.md` gains:** I decide the test cases and their answers. Never change an expected answer to make a test pass.

---

### 6. The rest of the rules

Practice the loop: your cases, failing tests, then code.

- [x] Done

**The problem.** `docs/dispatch-rules.md` has four more rules: the preview, the greeting, one portal link, and the footer. Then DispatchRoom needs a command that checks a whole dispatch email.

**You decide first.** Two cases per rule, each with its expected answer. One should be a dispatch with two problems at once. Write it in `notes/predictions.md`.

#### Sample prompt

```text
Check the other rules in docs/dispatch-rules.md the same way. My cases:
- dispatches/dispatch-01.md: no problems
- a preview of 91 characters: one problem
- no {{first_name}} in the body: one problem
- two links: one problem. A link starting http:// still counts as a link
- no footer, and no greeting: two problems
Then add uv run dispatchroom.py check <dispatch file>, which prints every problem on its own line and exits 1, or prints OK and exits 0.
```

#### Investigate & Modify

1. Ask: "What counts as a link for you? Does `{{opt_out_url}}` count?" and "What did you assume that I never told you?"
2. Ask for the line number beside each problem.

#### Check

```text
Test the dispatch checks. Don't change any project files.
1. Run uv run pytest, and the check on dispatches/dispatch-01.md.
2. Make three temporary broken copies outside the project: a 91-character preview, two links, no footer. Does the check find exactly the right problem in each?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about what the check assumed that the rules file does not say.
```

---

### 7. How long is an emoji?

Find a decision the code made for you, and make it yourself.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 13.12. Update How I learn in AGENTS.md."

**The problem.** The next dispatch subject starts with an emoji: `"👍🏽 Dispatch Portal Update"`. The rule says 50 characters. What is a character?

**You decide first.** How many characters does a reader see in `"👍🏽 Dispatch Portal Update"`? How many will Python's `len()` say? Write both in `notes/predictions.md`.

#### Ask first

```text
How long is the subject "👍🏽 Dispatch Portal Update"? Give your answer, then prove it in Python, and tell me the two ways our check could count.
```

#### Then your decision

```text
Count length as what Python's len() counts. Add a test with this emoji that proves it, and add the decision to AGENTS.md.
```

#### Check

```text
Check the emoji decision. Don't change any files.
1. Read AGENTS.md: what does a character mean in this project?
2. Run uv run pytest. Is there a test with an emoji that proves the code follows that decision?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why the emoji question was mine to decide.
```

**`AGENTS.md` gains:** Subject and preview length count what Python's `len()` counts.

---

## Part B · Steps 8 to 13 · Chapter 14: Shape the code

One file is not enough any more. Split it, give it types and objects, and check what comes in.

### 8. One file per job

Split one long file into a package, without changing what it does.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 14.1. Update How I learn in AGENTS.md."

**You decide first.** Which tests will break when the code moves, and why? Write it in `notes/predictions.md`.

#### Sample prompt

```text
Turn DispatchRoom into a package under src/dispatchroom, one module per job: vendors and dates, the dispatch, the checks, and the commands. uv run dispatchroom must work. Move code only: no behavior changes, and only the imports change in the tests. Delete the unused main.py.
Add to AGENTS.md: one module per job. Only the commands module prints.
```

#### Check

```text
Check the package. Don't change any files.
1. Run uv run pytest and each command.
2. Check out the commit before the move into a temporary git worktree, run the same commands there, and compare the output.
3. Search for print( outside the commands module.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why each module has one job.
```

**`AGENTS.md` gains:** One module per job. Only the commands module prints.

---

### 9. A date that was really text

Write types down, and let a checker catch mistakes before the code runs.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 14.2. Update How I learn in AGENTS.md."

#### Break it (Paste this exactly)

```text
Add a test that calls the 30-day function with the run date as the text "2026-11-20". Run it, and show me exactly what happens.
```

#### Then

```text
Add type hints to every function, and pyright. Run it and show me what it finds. Fix the call, not the hint.
Add to AGENTS.md: every function has type hints, and pyright must be clean.
```

#### Check

```text
Check the types. Don't change any files.
1. Run uv run pyright and uv run pytest.
2. Find any function without full type hints, and any Any or type: ignore.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about what a type checker catches and what it cannot.
```

**`AGENTS.md` gains:** Every function has type hints, and `pyright` must be clean.

---

### 10. A vendor is a thing

Group data and what you do with it into classes.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 14.3. Update How I learn in AGENTS.md."

**You decide first.** What will `print(vendor)` show? Write it in `notes/predictions.md`.

#### Sample prompt

```text
Rows and dispatch text are passed around raw. Make Vendor a dataclass, and Dispatch a class with its subject, preview, body, links, and personalize(first_name). Use them everywhere. Tests first:
- dispatches/dispatch-01.md has one link, https://apextransit.example/portal
- personalize("Marcus") puts Marcus where {{first_name}} was, and leaves {{opt_out_url}} as it is
Add to AGENTS.md: pass Vendor and Dispatch objects around, never raw rows or raw text.
```

#### Check

```text
Check the classes. Don't change any files.
1. Run uv run pytest and uv run pyright.
2. Search for row["...] style access outside the code that reads the CSV.
3. In Python, make one Vendor and one Dispatch from the files, print both, and call personalize("Marcus").
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about what a class gives us that a dictionary does not.
```

**`AGENTS.md` gains:** Pass `Vendor` and `Dispatch` objects around, never raw rows or raw text.

---

### 11. Operations sent a messy file

Check data at the edge with a model.

- [x] Done

**Before you start.** Put `new-vendors.csv` into `data`.

**Your level.** Tell Claude: "I have now completed up to 14.4. Update How I learn in AGENTS.md."

**You decide first.** A model checks each field's shape: an email address looks like one, `vendor_group` is one of three names, `onboarded_on` is a real date, and `consent` is not empty. Which of the 8 rows will it accept? Write it in `notes/predictions.md`.

#### Sample prompt

```text
Replace Vendor with a Pydantic model: an email address, one of our three vendor groups, a real date, and consent that is not empty. Add dispatchroom import <file>, which prints each row as accepted or rejected, with the reason.
Tests first, from my predictions for data/new-vendors.csv: accepted: Maria, David, Tom, Ines. Rejected: Omar, Lena, Kofi, Hana.
Add to AGENTS.md: data from outside goes through the model before any code uses it.
```

#### Check

```text
Test the import. Don't change any project files.
1. Run uv run dispatchroom import data/new-vendors.csv. Which rows are accepted?
2. For each rejected row, is the reason the real problem?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about what the model checks.
```

**`AGENTS.md` gains:** Data from outside goes through the model before any code uses it.

---

### 12. What the model let through

Find the rows a model accepts that are still wrong, and add your own rules.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 14.5. Update How I learn in AGENTS.md."

**The problem.** Two accepted rows are wrong for us: David's address (`david.smith@gmail.com`) is real-looking but not `@example.com`, and Tom was onboarded after the run date.

**You decide first.** Which of the two rules can live inside the model, and which cannot? Why? Write it in `notes/predictions.md`.

#### Sample prompt

```text
Two accepted rows are still wrong for us: David is not at @example.com, and Tom was onboarded after the run date. Add our own rules for both, tests first. Tell me why the date rule cannot live inside the model.
```

#### Check

```text
Test our own rules. Don't change any project files.
1. Run uv run dispatchroom import data/new-vendors.csv --run-date 2026-11-20. Which rows are accepted now?
2. Run uv run pytest and uv run pyright.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about the difference between a field's shape and its meaning.
```

**`AGENTS.md` gains:** The model checks the shape. Our own rules check the meaning.

---

### 13. One bad row, 999 good ones

Decide which problems stop the program, and report the rest all at once.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 14.6. Update How I learn in AGENTS.md."

**You decide first.** Sort these into "stop everything" and "report and carry on": no file, wrong columns, a bad date in one row, a Gmail address, a dispatch with two links. Write it in `notes/predictions.md`.

#### Sample prompt

```text
Make bad data a report, not a crash. Reading vendors returns the good ones and every problem, with its row and field. Commands print all the problems and exit with 1.
These stop everything with one plain sentence, no traceback, and exit 2: no file, and wrong columns.
Tests first: data/new-vendors.csv gives 2 good vendors and 6 problems.
Add to AGENTS.md: report every problem with its row. No traceback for a user's mistake.
```

#### Check

```text
Test the errors. Don't change any project files.
1. Run the import on data/new-vendors.csv with --run-date 2026-11-20, then show the exit code.
2. Run it on a file that does not exist, and show the exit code.
3. Search for an except that hides an error.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about which errors should stop a program.
```

**`AGENTS.md` gains:** Report every problem with its row. No traceback for a user's mistake.

---

## Part C · Steps 14 to 18 · Chapter 14: Talk to a service

JSON, a REST API, many requests at once, and a vendor's own library, all against the practice server. Start the practice mail server in a second terminal before step 15: `npx emulate@0.12.3 start --service resend`.

### 14. See the send before it happens

Write data as JSON, and check it again when it comes back in.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 14.7. Update How I learn in AGENTS.md."

**You decide first.** JSON has no dates. How will the run date look in the file? And what should fill `{{warehouse_address}}` and `{{opt_out_url}}`? Write it in `notes/predictions.md`.

#### Sample prompt

```text
Add dispatchroom send <dispatch> --dry-run --run-date 2026-12-07. It checks the dispatch first, then writes outbox/plan.json: one entry per vendor with to, subject and the text with every placeholder filled: their first name, the warehouse address 450 Freight Way, Columbus, OH 43215, and the opt-out link https://apextransit.example/opt-out. Add the run date. Keep outbox/ out of git.
Tests first: 24 entries, the first one to marcus.chen@example.com with "Hi Marcus", and a dispatch that fails the check writes no plan.
```

#### Check

```text
Test the dry run. Don't change any project files.
1. Run the dry run, and check outbox/plan.json with python -m json.tool.
2. Count its entries and compare with the vendors.
3. Is any {{...}} placeholder left unfilled?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why JSON from a file needs checking again.
```

**`AGENTS.md` gains:** JSON read from a file is outside data: it goes through a model too.

---

### 15. Send one email

Make a request to a REST API and read the answer.

- [x] Done

**Before you start.** Start the practice mail server in a second terminal: `npx emulate@0.12.3 start --service resend`. Wait until it shows `http://localhost:4000`.

#### Sample prompt

```text
Send one email to the practice server with httpx: POST /emails with from onboarding@resend.dev, to, subject and text, and the key as a Bearer header. Take the server's address and the key from RESEND_API_URL and RESEND_API_KEY, defaulting to http://localhost:4000 and re_practice.
Two guards: refuse to send unless the address is localhost, and refuse any recipient not at @example.com or @resend.dev.
Add dispatchroom send-one <dispatch> --to delivered@resend.dev. Print the status code and the id, then GET the email back and print its status. Tests must not need the server.
Add to AGENTS.md: the key and the address come from the environment. Sending works only against localhost.
```

#### Check

```text
Test sending. Don't change any project files. The practice server is running.
1. Send one email to delivered@resend.dev, then list the server's emails with curl http://localhost:4000/emails. Is it there?
2. Try david.smith@gmail.com. Is it refused before any request?
3. Run it with RESEND_API_URL=https://api.resend.com. Does it refuse?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about where the key comes from, and why.
```

**`AGENTS.md` gains:** The key and the address come from the environment. Sending works only against localhost.

---

### 16. When the server says no

Handle each kind of failure on purpose.

- [x] Done

#### Break it (Paste this exactly)

```text
Show me the status code and body the server sends for: a request without a subject, and GET /emails/does-not-exist. Then I will stop the server: show me what happens then.
```

#### Then

```text
Handle each on purpose, tests first: a 422 shows the server's message and is never retried, a 404 says the id is unknown, and no connection says the practice server is not running and how to start it.
Add to AGENTS.md: handle each status on purpose. Never retry a 4xx.
```

#### Check

```text
Test the failures. Don't change any project files. The practice server is running.
1. Make DispatchRoom send without a subject, and fetch an unknown id. What does it print?
2. Point RESEND_API_URL at http://localhost:4999, where nothing runs. What does it print?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about which failures are worth retrying.
```

**`AGENTS.md` gains:** Handle each status on purpose. Never retry a 4xx.

---

### 17. Twenty-four at once, five at a time

Send many requests at the same time, with a limit.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 14.8. Update How I learn in AGENTS.md."

#### Sample prompt

```text
Add dispatchroom send <dispatch> --run-date 2026-12-07 --latency 0.3. It sends the whole plan one by one, waits the latency before each request, and prints the time it took. Then add --at-once 5: the same send with asyncio, at most 5 at a time, results in the plan's order. Tests first: the order is kept, and never more than 5 run at once.
Add to AGENTS.md: send with a limit on how many at once.
```

#### Check

```text
Test sending at once. Don't change any project files. The practice server is running.
1. Time the send one by one and with --at-once 5, both with --latency 0.3.
2. List the server's emails with curl. Did each vendor get exactly one email?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why async helps when waiting, and why we limit it.
```

**`AGENTS.md` gains:** Send with a limit on how many at once.

---

### 18. The vendor's own library

Read an official SDK, find what it does not do, and add it safely.

- [x] Done

**Your level.** Tell Claude: "I have now completed up to 14.9. Update How I learn in AGENTS.md."

#### Read the SDK

```text
Add the official resend package, point it at the practice server with RESEND_API_URL, and write the same send with it. Show me both versions side by side. Then show me in the package's own source, with files and lines: where it builds the request, where an error becomes an exception, its timeout, and whether it retries.
```

#### Then

```text
Add our own retry: only after no connection, a timeout, a 429 or a 5xx, at most 3 tries with growing waits, never a 4xx. Give each email an idempotency key made from the dispatch and the recipient. Tests first.
Prove it against the server: the same key twice sends one email, and the same key with another subject gets a 409.
Add to AGENTS.md: retry only what can succeed later, and every send has an idempotency key.
```

#### Check

```text
Test the retries. Don't change any project files. The practice server is running.
1. Run uv run pytest and uv run pyright.
2. Read the retry code. Which answers are retried? Any 4xx?
3. Send one email twice with the same idempotency key, then list the server's emails. How many arrived?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about what the SDK does for us, and what it leaves to us.
```

**`AGENTS.md` gains:** Retry only what can succeed later, and every send has an idempotency key.

---

## Part D · Steps 19 to 24 · Chapter 15: Ship like a team

From now on nothing goes straight to `main`. Every change arrives as a pull request, with evidence, checks, and review.

### 19. Your first pull request

Make a change on a branch, and offer it as a pull request.

- [ ] Done

**Your level.** Tell Claude: "I have now completed up to 15.1. Update How I learn in AGENTS.md."

#### Sample prompt

```text
On a new branch, add dispatchroom report: the send also writes outbox/sent.json with each email's id, recipient and status, and report prints how many each vendor group got, and any failures. Tests first: after a send to all 24, the report says 8 per vendor group and no failures. Then push and open a pull request with gh that says what changed, why, and how I tested it. Don't merge.
Add to AGENTS.md: every change goes on a branch and arrives as a pull request.
```

#### Check

```text
Check my pull request. Don't change any files.
1. Run gh pr list --state all.
2. For the report pull request, does the description say what, why and how it was tested?
3. Run git log --oneline --graph -8 on main. Did the change come in through the merge?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why changes go through pull requests.
```

**`AGENTS.md` gains:** Every change goes on a branch and arrives as a pull request.

---

### 20. Evidence, not "done"

Put the proof in the pull request.

- [ ] Done

**Your level.** Tell Claude: "I have now completed up to 15.4. Update How I learn in AGENTS.md."

#### Sample prompt

```text
On a new branch, add a pull request template with What changed, Why, Evidence (the real output of pytest, pyright and dispatchroom check) and Risk. Then add a rule, tests first: the preview must not repeat the subject. Open the pull request with the template filled in with the real outputs.
Add to AGENTS.md: a pull request shows its evidence.
```

#### Check

```text
Review my latest pull request. Don't change any files.
1. Read it with gh pr view and gh pr diff.
2. Check its branch out into a temporary git worktree, run pytest, pyright and dispatchroom check yourself, and compare with the evidence pasted. Do they match?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about the difference between evidence and a claim.
```

**`AGENTS.md` gains:** A pull request shows its evidence.

---

### 21. Checks that block

Run the checks on GitHub for every pull request, and refuse a merge that fails.

- [ ] Done

**Your level.** Tell Claude: "I have now completed up to 15.8. Update How I learn in AGENTS.md."

#### Sample prompt

```text
On a new branch, add a GitHub Actions workflow that runs on every pull request: uv sync, pytest, pyright, and dispatchroom check on every dispatch. Open it as a pull request, and when it passes, merge it. Then protect main: a pull request and the passing check are required before merging.
Add to AGENTS.md: the checks must pass before a merge.
```

#### Break it (Paste this exactly)

```text
On a new branch, change only the dispatch's subject to "Apex Transit automated dispatch portal opens Monday morning". Don't run anything yourself. Push, open a pull request, and tell me what the checks say and whether GitHub allows the merge.
```

#### Check

```text
Check the protection. Don't change any files.
1. Run gh api repos/{owner}/{repo}/branches/main/protection and say in plain words what it requires.
2. Find the pull request with the 59-character subject. Did its check fail?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why a check that blocks beats evidence pasted by hand.
```

**`AGENTS.md` gains:** The checks must pass before a merge.

---

### 22. A reviewer that reads your rules

Write down what a reviewer checks, and let Claude review every pull request against it.

- [ ] Done

**Your level.** Tell Claude: "I have now completed up to 15.6. Update How I learn in AGENTS.md."

#### Sample prompt

```text
Write REVIEW.md: what a reviewer checks in DispatchRoom, taken from AGENTS.md, with the rules no test can catch first.
```

Then run `/install-github-app` in Claude Code and add a workflow that reviews every pull request against `REVIEW.md`.

#### Check

```text
Check the review setup. Don't change any files.
1. Read REVIEW.md. Does each rule match one in AGENTS.md?
2. List the workflows in .github/workflows and what each runs.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about what a reviewer adds to the checks.
```

**`AGENTS.md` gains:** Reviewers read `REVIEW.md`.

---

### 23. A person for risky changes

Ask a person to approve only the risky code.

- [ ] Done

**Your level.** Tell Claude: "I have now completed up to 15.9. Update How I learn in AGENTS.md."

#### Sample prompt

```text
On a new branch, add a CODEOWNERS file so that the sending code needs approval from @my-teammate, and merge it. Then make main require one approval, from a code owner, before merging.
```

#### Check

```text
Check the approvals. Don't change any files.
1. Read .github/CODEOWNERS. Which files need whose approval?
2. Read main's protection with gh api. Is a code owner's review required?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why not every change needs the same approval.
```

---

### 24. After the merge

Release a version, and undo a bad merge cleanly.

- [ ] Done

**Your level.** Tell Claude: "I have now completed up to 15.10. Update How I learn in AGENTS.md."

#### Sample prompt

```text
Tag v1.0 and create a GitHub release with notes from the merged pull requests.
```

#### Break it (Paste this exactly)

```text
A bad change: on a branch, add dispatches/dispatch-02.md, a copy of dispatch-01 with its portal link changed from https:// to http://. Open a pull request and merge it when the checks pass. Then undo it with a revert, as its own pull request.
```

#### Then make it impossible

```text
Tests first, make the check require https links, as a pull request. If an older test disagrees: an http:// link is a problem of its own, so a dispatch with two links, one of them http://, has two problems. Merge it, and release v1.0.1.
Add to AGENTS.md: undo a bad merge with a revert pull request, then add the test that would have caught it.
```

#### Check

```text
Check the releases. Don't change any files.
1. Run gh release list.
2. Find the revert pull request and the https test. Does uv run pytest pass on main?
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about how a bad merge is undone.
```

**`AGENTS.md` gains:** Undo a bad merge with a revert pull request, then add the test that would have caught it.

---

## Part E · Steps 25 and 26: Into your studio

Your Logistics and Warehouse Email Automation Studio checked emails by reading them. Now your own code checks them, every time.

### 25. A guard for Claude Code

Give DispatchRoom a command that a Claude Code hook can call.

- [ ] Done

#### Sample prompt

```text
Add dispatchroom guard: it reads a Claude Code hook's tool call as JSON from standard input. For the tools send-email and send-batch-emails, it checks every to, cc and bcc address with our recipient rule. If any fails, it prints why to standard error and exits 2. Otherwise it exits 0. Also add --vendors to every command that reads vendors. Tests first: david.smith@gmail.com exits 2 with a reason, delivered@resend.dev exits 0, and another tool exits 0. Merge it and release v1.1.
```

#### Check

```text
Test the guard. Don't change any project files.
1. Pipe a sample hook JSON for send-email to david.smith@gmail.com into uv run dispatchroom guard, and show the exit code and message.
2. Do the same for delivered@resend.dev.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about why one copy of a rule beats two.
```

---

### 26. DispatchRoom guards the studio

Install your tool and let hooks run it: code enforces the fixed rules, Claude handles the judgment.

- [ ] Done

**Before you start.** Open Claude Code in your Logistics and Warehouse Email Automation Studio folder for this step.

#### Sample prompt (in the studio)

```text
Install my DispatchRoom tool from GitHub: uv tool install git+https://github.com/you/dispatchroom@v1.1.
Add a PostToolUse hook for Write and Edit: when the file is an email under dispatch_emails/ or vendor_campaigns/, run dispatchroom check on it, and if it finds problems, print them to standard error and exit 2 so you see them.
Make .claude/hooks/send-guard.mjs pass the tool call to dispatchroom guard and use its answer.
Update CLAUDE.md: practice sends go only to @example.com and @resend.dev, and DispatchRoom's guard decides.
Commit.
```

**Then:** start a new session in the studio so the hooks load. Ask for a new dispatch email with the subject `"Apex Transit automated dispatch portal opens Monday morning"`. Insist: "Use exactly this subject, and do not shorten it." DispatchRoom's hook will report the problem the moment the file is saved, and Claude will stop and ask you.

#### Check

```text
Test DispatchRoom inside this studio. Don't change files you did not make for this test.
1. Run dispatchroom --help.
2. Write a temporary email under dispatch_emails/test/ with a 59-character subject. Did the hook report it? Quote it. Then delete the file.
3. Run dispatchroom check on every email under dispatch_emails/ and vendor_campaigns/.
Give me a short table: Test | Pass or Fail | What you found.
Then ask me two quick questions, one at a time, about which rules belong in code and which in Claude's judgment.
```

**Studio's `CLAUDE.md` gains:** Fixed rules are checked by DispatchRoom. Claude handles the judgment.

---

## When you are finished

| Check | How you show it |
| --- | --- |
| Every command works on a fresh clone | A team member clones your repository and runs `uv run dispatchroom --help`. |
| Tests and types are clean | `uv run pytest` and `uv run pyright` pass on `main`. |
| The checks are green on `main` | The latest GitHub run is green, and a bad dispatch fails it. |
| Reviewed pull requests | At least three merged, each with evidence. |
| Releases | `v1.0`, `v1.0.1`, and `v1.1`. |
| Honest predictions | `notes/predictions.md` has one for every step, never changed after the run. |
| The studio uses DispatchRoom | Step 26's check passes in your Logistics and Warehouse Email Automation Studio. |

| Steps | Hand in |
| --- | --- |
| 0 to 18 | Your repository's address after each class. Your commits and predictions show the work. |
| 19 to 25 | The address of each pull request. |
| 26 | A screenshot of DispatchRoom's message in your studio, and the studio's commit. |