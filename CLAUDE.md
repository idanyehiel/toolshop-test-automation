# CLAUDE.md — Toolshop Test Automation (Take-Home Exercise)

Source of truth: the take-home brief (kept locally, git-ignored). This file captures every guideline from it.
**Follow these rules strictly during implementation.**

## Goal
Build the first automated test suite for **Toolshop**, an online hardware store, as its first test automation engineer:
explore the app → write a short test plan → build the suite → run it in CI with a public dashboard → wrap up docs.
Reasoning matters more than the number of tests. A smaller, well-understood suite beats a large rushed one.

## Application under test
| Resource | Link |
|---|---|
| Web app | https://practicesoftwaretesting.com |
| API docs (Swagger) | https://api.practicesoftwaretesting.com/api/documentation |

- Free, shared, public service. Nothing to install or host.
- **Max 4 parallel workers** against it. **No performance or load tests.**
- Other people use the site (including the demo accounts) at the same time → tests must tolerate shared state.
- Demo accounts may be used. How users and test data are handled is our decision (prefer isolated/self-created data).

## How the team will use the suite (design drivers)
- Runs on **every PR and nightly**; **several runs often in parallel** → no cross-run collisions on data.
- Runs against **more than one environment** → base URLs / config must be configurable, not hard-coded.
- **Other engineers will extend it** → easy to understand, clear structure, consistent patterns.
- **Trustworthy results**: green = store works, red = something actually wrong → no flakiness, no false positives/negatives.

## Time & pacing (total ~4–5 h, hard stop at 5 h)
| Part | What | Suggested time |
|---|---|---|
| 1. Explore & plan | Explore app + API, write & commit test plan | 45–60 min |
| 2. Build | Project setup, sanity + progression sets | 2–2.5 h |
| 3. Pipeline & dashboard | GitHub Actions + test-run dashboard | 45 min |
| 4. Wrap up | Update plan, README, verify submission | 30 min |

- Anything planned but not done → document it (README "Directions I didn't finish").
- Note roughly the time spent in the README (honesty is fine).

## Part 1 — Explore & plan: `TEST_PLAN.md` (1–2 pages)
Must cover:
- **Risks** — most important things that could go wrong for the store, and why. **Ranked.**
- **Scope and layers** — what is automated and at which layer (UI, API, or both), with a short reason per choice.
- **Out of scope** — what is deliberately *not* automated, and why.
- **Approach** — tool/framework choices and anything else shaping how the suite is built.

Rules:
- **Commit `TEST_PLAN.md` BEFORE committing any test code.**
- Plan may change later — **do not rewrite the original**; changes go into a "What changed" section in Part 4.

## Part 2 — Build the suite
Public GitHub repo, any language/framework. Two test sets:

| Set | Purpose | When it runs |
|---|---|---|
| **Sanity** | Small, fast, most critical paths. "Is the store fundamentally working?" | Every push. Finish within a few minutes. |
| **Progression** | Broader, checks features in more depth. | Separately from sanity (e.g. PRs, nightly, on demand — our choice). |

Hard constraints (whole suite):
- **At most 10 browser (UI) tests in total across both sets.** Each case counts, **including every variation of a data-driven/parametrized UI test.** Choose carefully.
- **API tests unlimited**, but the **complete pipeline (both sets) must finish within 5 minutes** on a standard GitHub-hosted runner.
- Tests **must run in parallel** (up to 4 workers).
- **No credentials, tokens or secrets committed** to the repo (use env vars / GitHub secrets).

## Part 3 — Pipeline & dashboard
- **GitHub Actions** workflow running sanity and progression as described above.
- **Test-run dashboard** that:
  - is **free** and opens via a link **without logging in** to anything;
  - shows **latest run results, including failure details**;
  - shows **history across runs** (trends, not just one result).
- Dashboard tool is our choice.
- The workflow **must have run on the final commit**.

## Part 4 — Wrap up
- Add **"What changed"** section to `TEST_PLAN.md`: how the plan changed once building started, and why.
- `README.md` must include:
  - how to run the suite locally, **including each test set on its own**;
  - **link to the dashboard**;
  - **key design decisions**, briefly explained;
  - section **"Directions I didn't finish"**: planned/started/wanted but not completed, what's next, known weaknesses;
  - **roughly how much time was spent**;
  - any assumptions made where the brief was unclear;
  - note if the site was down/slow (with approximate time).

## AI usage & prompt log
- AI tools allowed and encouraged.
- **Keep a prompt log in `llm-log/`** — prompts **unedited**, including ones that failed or led the wrong way.
- For each prompt/session, **note which commit it led to** (commit hash, or reference the log file in the commit message).
- Agent/IDE session exports are acceptable.
- Work is split into multiple sessions; each session's prompts go into `llm-log/`.
- The candidate is responsible for (and will be asked to explain) all code and decisions in the repo.

## Git / commit rules
- **Commit as you go, in small steps.** Never squash or rewrite history (no force-push, no rebase of pushed work).
- Reference the relevant `llm-log/` file in commit messages where applicable.
- Everything (code, pipeline, plan, README, prompt log, extra docs e.g. `docs/`) must live in the single **public** repo.
- The brief PDF itself is git-ignored and must not be committed.

## Submission checklist
| Item | Requirement |
|---|---|
| `TEST_PLAN.md` | Committed before test code + "What changed" section |
| Test suite | Sanity + progression, within Part 2 constraints (≤10 UI tests, parallel, ≤5 min, no secrets) |
| GitHub Actions workflow | Has run on the final commit |
| Dashboard link | In README; opens without login; shows run history |
| `README.md` | Incl. "Directions I didn't finish" and time spent |
| `llm-log/` | Unedited prompts, linked to commits |
| Commit history | Complete, not squashed |

Before submitting: open the repo link in a private (logged-out) browser window and confirm everything is visible.

## Working agreements for Claude in this repo
- Before adding any UI test, count existing UI test cases (incl. parametrized variants) — never exceed 10.
- Keep worker count ≤ 4 in all configs (local and CI).
- Never hard-code credentials or environment URLs; read from env/config with safe defaults for public URLs only.
- Favor API-layer tests for breadth and UI tests only for critical user journeys.
- Design test data to be unique per run/worker so concurrent runs don't collide.
- Don't commit unless asked; when committing, keep commits small and descriptive.
- **Keep everything simple.** The main goal is testing the **customer side** of the store (browse, cart, checkout, account). Avoid over-engineering.

## Code rules (follow on every change)
- **Follow the plan.** Structure, layers, tools and test data rules come from `TEST_PLAN.md`; don't drift from it silently.
- **Code location:**
  - `config/` — environments and settings only.
  - `src/api/` — one client per area; methods only call endpoints (plus small setup helpers that return ready data).
  - `src/pages/` — one Page Object per screen; `data-test` locators only; actions and reads, no assertions.
  - `src/data/` — test data factories and fixed data (addresses, cards).
  - `tests/conftest.py` — fixtures and pytest hooks only; logic lives in `src/`.
  - `tests/api/`, `tests/ui/` — tests only.
- **Tests have no logic inside:** no loops, branching, payload building or raw HTTP/locator calls. A test arranges via fixtures/helpers, acts through a client or page, and asserts. Anything more goes into `src/` or a fixture.
- **Reuse, no duplication:** before writing a helper, check whether one exists; repeated code moves into one shared function.
- **Docstrings:** a short (one-line) docstring on every helper, client method, page method and fixture. Test names describe the behavior, so tests need no docstring.
- **Comments:** no inline comments that repeat the code or narrate. Only a short comment for a non-obvious *why* (e.g. an API quirk).
- **Style and good practices:** PEP 8, type hints on function signatures, clear descriptive names, small focused functions, no unused code or imports, no magic values (named constants or config).
- **Simple and readable** beats clever. If a reviewer needs an explanation, simplify it.
