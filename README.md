# DispatchRoom

A command-line tool for Apex Transit Solutions' vendor dispatch emails. It reads vendor contacts, checks a dispatch email against the rules, and sends it to a **practice** mail server on your own machine.

**Try the interactive guide:** https://asifkhan83.github.io/dispatchroom/. It builds commands for you, and checks a dispatch email as you type.

## Install

You need [uv](https://docs.astral.sh/uv/) and, for sending, [Node.js](https://nodejs.org/) (for `npx`).

```bash
git clone https://github.com/Asifkhan83/dispatchroom.git
cd dispatchroom
uv sync
```

Every command starts with `uv run dispatchroom`.

## The commands at a glance

| Command | What it does | Needs the server? |
|---|---|---|
| `vendors [file]` | Counts vendors, by group, with valid consent | No |
| `next-dispatch` | Shows the first Monday of next month | No |
| `check <dispatch>` | Checks a dispatch email against the rules | No |
| `import <file>` | Accepts good vendor rows, reports bad ones with their row | No |
| `send <dispatch> --dry-run` | Writes the whole plan to `outbox/plan.json`, sends nothing | No |
| `send-one <dispatch> --to <address>` | Sends one email | Yes |
| `send <dispatch>` | Sends the plan to every vendor | Yes |

`--run-date YYYY-MM-DD` sets the day the tool works from. Without it, the tool uses today.

## 1. Look at the vendors

```bash
uv run dispatchroom vendors --run-date 2026-11-20
```

```text
Total vendors: 24
high-volume freight carriers: 8
local LTL couriers: 8
packaging supply vendors: 8
Valid consent: 24
```

Use another file with `vendors data/six_vendors.csv`. Add `--since-days 30` or `--since 2026-10-01` to count recent vendors.

## 2. Check a dispatch email

A dispatch file is plain text. The rules are in [docs/dispatch_rules.md](docs/dispatch_rules.md):

1. Line 1 is `Subject: ...`, 50 characters or fewer.
2. Line 2 is `Preview: ...`, 90 characters or fewer.
3. It greets with `{{first_name}}`.
4. It has exactly one link, written `[Button text](https://...)`.
5. It ends with the footer: a line starting `You're getting this because`, then a line with `Opt out: {{opt_out_url}}`.

```bash
uv run dispatchroom check dispatches/dispatch_01.md
```

A good file prints `OK`. A bad one lists every problem:

```text
line 1: too long
no {{first_name}} greeting
line 6: more than one link
footer missing
```

## 3. Import new vendors

```bash
uv run dispatchroom import data/new-vendors.csv --run-date 2026-11-20
```

Good rows are accepted. Each bad row is reported with its row number, field and reason, for example `row 3 (David), email: not an @example.com address`.

## 4. See the send before it happens

```bash
uv run dispatchroom send dispatches/dispatch_01.md --dry-run --run-date 2026-12-07
```

This writes `outbox/plan.json`: one entry per vendor, with their name and the warehouse address and opt-out link filled in. Nothing is sent.

## 5. Send to the practice server

Start the practice server in a second terminal and wait until it shows `http://localhost:4000`:

```bash
npx emulate@0.12.3 start --service resend
```

Send one email:

```bash
uv run dispatchroom send-one dispatches/dispatch_01.md --to delivered@resend.dev
```

```text
Status code: 200
Id: 5a324710-8875-4ea7-9069-f8e26098b992
Status: delivered
```

Add `--with-resend` to send the same email through the official `resend` package.

Send the whole plan, one by one or several at once:

```bash
uv run dispatchroom send dispatches/dispatch_01.md --run-date 2026-12-07 --latency 0.3
uv run dispatchroom send dispatches/dispatch_01.md --run-date 2026-12-07 --latency 0.3 --at-once 5
```

`--latency` waits that many seconds before each request. `--at-once 5` sends at most 5 at a time, and the results still come back in the plan's order. In our runs, 24 emails took 9.5 seconds one by one and 2.3 seconds five at a time.

### Settings

| Environment variable | Default |
|---|---|
| `RESEND_API_URL` | `http://localhost:4000` |
| `RESEND_API_KEY` | `re_practice` |

### Safety guards

- Sending works only against `localhost`. Any other address stops with `Sending works only against localhost.`
- Recipients must be at `@example.com` or `@resend.dev`.
- Every email has an idempotency key made from its subject, text and recipient, so sending the same email twice makes one email.
- No connection, a timeout, a 429 or a 5xx is retried: at most 3 tries, waiting 1 then 2 seconds. A 4xx is never retried.
- With no server running, you get `The practice server is not running. Start it with: npx emulate@0.12.3 start --service resend`.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Everything worked |
| 1 | Problems were found, such as bad rows, a failed check, or an email that wasn't sent |
| 2 | The tool stopped, for example a missing file, a refused address, or the server is down |

## Files

| Path | What it holds |
|---|---|
| `data/vendors.csv` | The 24 vendors |
| `data/new-vendors.csv` | Vendors to import, some with mistakes on purpose |
| `dispatches/dispatch_01.md` | A dispatch email that passes the check |
| `outbox/plan.json` | The plan written by `send` |
| `src/dispatchroom/` | The code, one module per job |
| `tests/` | One pytest test per behavior |

## For developers

```bash
uv run pytest
uv run pyright
```

The project rules are in [AGENTS.md](AGENTS.md).
