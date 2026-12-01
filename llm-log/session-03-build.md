# Session 03 — Building the suite (Part 2)

- **Tool:** Claude Code (CLI)
- **Led to commits:**
  - _filled in as commits are made_

## Prompts (unedited)

### Prompt 1
```
tart the build — Part 2
```

**Outcome:** Claude backfilled `c77722c` into the session-02 log, opened this log, and proposed the build order,
starting with the project setup.

### Prompt 2
```
yes go ahead with step 1
all the step 1 should be actually the infra of the project
```

**Outcome:** Claude built the project infrastructure (no tests yet): `requirements.txt`, `pytest.ini` (markers,
4 workers, Chromium, Allure), `config/settings.py` (environments via `TEST_ENV`), `src/api/clients.py` (one client
per area), `src/data/factories.py` (unique users, valid address, card), and `conftest.py` (health check, Allure
environment info, API client and per-test data fixtures). Checked with a throwaway test, which was then deleted.
The first health check used `urllib` and failed on SSL certificates on the local Python, so it was switched to
Playwright's HTTP client.

### Prompt 3
```
few comments - 
i think the conftest location should be under tests and not in the root
the pdf you can move to be under docs
make sure we fully cover the api requests classes according to the plan
create the pages files under pages (empty for now just to get the structure)
```

**Outcome:** `conftest.py` moved to `tests/` (`pythonpath = .` added to `pytest.ini`); brief PDF moved to `docs/`
(still git-ignored). API clients split into one file per area and extended to cover every area in the plan:
`users.py` (+ refresh, logout, admin-only list), `products.py` (+ related, categories, brands, catalog writes),
`carts.py`, `checkout.py` (+ guest checkout, postcode lookup, invoice list), `contact.py`; added guest and
contact-message factories. Empty page-object files created under `src/pages/`. A throwaway check showed that
`/users/refresh` invalidates the old token (later calls with it get 401).

### Prompt 4
```
before commit and push please go over all the code added here in the first step in the implementation the project
see that everything is according to the plan
another thing - i want you to add some rules to your claude md and make sure to follow the rules during the inlementation:
no unrelevant in-line comments
short docstring for the helpers functions,
reuse functions and avoid code duplications
code style and good practices
code and functions locations
all according to the plan
make sure to keep the code simple and readable
the test should be with no functionallity inside
```

**Outcome:** Added a "Code rules" section to `CLAUDE.md`. Reviewed all step-1 code against it and the plan:
removed section-banner comments, added one-line docstrings everywhere, moved the repeated "check status and
return JSON" code into `BaseApi.expect_json` (used by `register_id`, `get_token`, `create_id`, `get_in_stock`),
removed calls not needed by the plan (cart delete, logged-in contact message), simplified the health check
(single dispose, named constants), added type hints to fixtures and hooks. Lint (ruff) clean; throwaway check passed.

### Prompt 5
```
yes commit and push
```

**Outcome:** Committed the `CLAUDE.md` code rules, then the project infrastructure with this log, and pushed.
