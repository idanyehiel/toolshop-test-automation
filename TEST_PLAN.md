# Test Plan — Toolshop

Toolshop is an online store for work tools: a product catalog with search, filters and sorting, product pages,
user accounts, a cart, a checkout, and a contact form, all backed by a REST API.
This plan describes the first version of its automated test suite. The main focus is the **customer side** of the store.

Exploration findings that support this plan: [docs/exploration-notes.md](docs/exploration-notes.md).

## 1. Risks (ranked)

| # | Risk | Why it matters |
|---|---|---|
| 1 | **Checkout fails or charges the wrong total** | Direct revenue loss. The most complex flow (cart → address → payment → order). |
| 2 | **Valid customers blocked by address validation** | Checkout silently rejects real addresses (a real Amsterdam address was rejected during exploration). Customers can't pay. |
| 3 | **Cart is wrong** (items or quantities lost, wrong line totals) | Feeds directly into what the customer pays. |
| 4 | **Cart lost when a guest signs in** | The customer has to rebuild the cart — a likely moment to give up and leave. |
| 5 | **Session renewal fails / customer logged out mid-purchase** | Login tokens live 5 minutes and are renewed silently in the background; if renewal breaks, customers are logged out during checkout. |
| 6 | **Sign-up or login broken, or data leaking between accounts** | Returning customers can't buy; one customer could see another's orders or personal data. |
| 7 | **Customers can't find products** (catalog, search, filter, sort, product page) | What can't be found can't be bought. |
| 8 | **Payment and order validation gaps** | Invalid payments or unavailable products accepted. Exploration already showed signs of this. |
| 9 | **Catalog can be changed without logging in** | Anyone could alter products or prices. |
| 10 | **Contact form broken** | Customers lose their support channel. Lower impact. |

The ranking drives priorities: sanity covers the top-ranked flows, browser-test slots go to the highest ranks first,
and if time runs out, the lowest ranks are dropped first.

## 2. Scope and layers

**General rule**
- **API** — business rules, data correctness, permissions and edge cases. Fast, stable, unlimited in number.
- **Browser (UI)** — only key customer journeys, to prove a real person can complete them through the screens. Slow, and limited to **10 tests** in total.
- **Both** — the most critical flows, where the logic must be right *and* the screens must work.

| Rank | Area | Layer | Reason |
|---|---|---|---|
| 1–2 | **Checkout / placing an order** (total, address validation) | Both | Most critical and complex flow. API checks totals and address rules; UI proves a customer can actually buy. |
| 3–4 | **Cart** (contents and totals; guest → signed-in handover) | Both | API checks quantities and prices precisely; UI checks what the customer sees and the cart handover, which happens in the browser. |
| 5 | **Session renewal** | API | A background token mechanism — nothing on screen to test. Renewal *after* the token has already expired is not covered: it needs a 5+ minute wait, and the pipeline must finish in 5 minutes. |
| 6 | **Sign-up, login and account security** | Both for sign-up/login; API for security | API covers rules and permissions (own orders only, admin endpoints blocked for customers); UI proves the forms work. |
| 7 | **Product discovery** | Both, mostly API | API covers all combinations cheaply; UI covers the main ways customers browse. |
| 8 | **Payment and order validation** | API | Many input combinations — ideal for data-driven API tests. |
| 9 | **Catalog changes without login** | API | Permissions are enforced on the server; the browser adds nothing. |
| 10 | **Contact form** | API | Low risk; one cheap check is enough. |

**Test sets**
- **Sanity** — a small, fast set of the most critical paths from the top-ranked areas (catalog loads, login, cart, checkout). Answers "is the store fundamentally working?"
- **Progression** — everything else, checking each area in more depth.

## 3. Out of scope

| Item | Reason |
|---|---|
| Admin panel and reports | Internal staff tool, not the customer journey. Admin endpoints are only used to check that customers are blocked from them. |
| Favorites and compare | Nice to have; not worth the limited browser-test slots for now. |
| Chat assistant and live shop activity | Nice-to-have features; the store works without them. |
| Localization | Testing it properly needs a stored file of expected text for every language and element — out of scope for now. |
| Performance and load | Forbidden by the brief; the site is shared. |
| Deep security / penetration testing | Needs specialized tools and could harm a shared site. Basic access checks are in scope (risks 6, 8, 9). |
| Other browsers and mobile | Not for now — Chromium only; browser-test slots are spent on journeys instead. |
| Password reset | Sends an email; we have no inbox to verify it. |
| Real payment processing | Payment is simulated on this site; there is no real payment provider to test. |

## 4. Approach

**Tools**
- **Python + pytest** — test runner; markers (`sanity`, `progression`) select each set, fixtures handle setup.
- **Playwright** — browser tests (auto-waiting, screenshots and traces on failure) and its built-in API client for API tests.
- **pytest-xdist** — parallel runs on **4 workers** (the brief's limit).
- **Allure Report** — results dashboard.

**Project structure**
- `config/` — environments and settings; `src/api/` — API client per area; `src/pages/` — Page Objects (one per screen, `data-test` locators only); `src/data/` — test data factories and valid addresses.
- `tests/api/` and `tests/ui/` — tests grouped by layer; the set is chosen by marker, so moving a test between sets is a one-word change.
- Tests describe *what* is checked; *how* to call the API or click the screen lives in one place, so a UI or API change is fixed once.

**Test data** (the site is live and shared, and several runs happen at once)
- Every test creates its **own data**: a fresh user registered through the API (unique email, `qa-auto-` prefix) and its own cart. Nothing is shared between tests, workers or runs.
- **No demo accounts** — they are shared with everyone and their state changes. As a result, **no credentials or secrets** are needed anywhere.
- Catalog data is **looked up at runtime**, never hard-coded; expected values (e.g. cart totals) are calculated from it.
- Tests check **rules** ("results are sorted", "order total equals cart sum"), not exact counts that others can change.
- A small fixed set of **valid addresses** for checkout. Login tokens are fetched fresh per test (they live 5 minutes).
- **Limitation:** customers can't delete their accounts or orders, so test data stays on the site. We keep the footprint small (few checkout tests, recognizable prefix).

**Environments**
- Named environments in one config file (`prod` = public site by default, `local` = a local Docker copy); chosen with `TEST_ENV`, with a one-off URL override. Adding an environment is one config entry.
- The report shows which environment each run used.

**Reliability** — a green run means the store works, a red run means something is wrong:
- A **health check** runs first; if the site is down, the run stops with a clear "environment down" message.
- **No automatic retries** — they hide real problems. Pass is green, fail is red.

**CI pipeline (GitHub Actions)**

| Trigger | Runs |
|---|---|
| Push (any branch) | Sanity |
| Pull request | Progression (sanity already runs on the push) — so every PR gets both, once each |
| Nightly | Sanity + progression |
| Manual | Choose set (`sanity` / `progression` / `all`) and environment |

- Steps: checkout → Python with cached packages → Chromium only → health check → run tests on 4 workers → save screenshots/traces → build and publish the report (always, also on failure).
- Sanity and progression run as separate jobs, side by side; target well under 5 minutes, with a hard timeout.
- Report publishing is queued (one at a time) so concurrent runs don't overwrite each other's history.

**Dashboard** — Allure Report on **GitHub Pages**: free, public link with no login, failure details (error, steps, screenshot and trace), and history with trend charts. Separate sections for sanity and progression, each with its own history.

## What changed
_To be added at the end of the exercise._
