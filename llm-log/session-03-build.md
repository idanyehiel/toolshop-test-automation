# Session 03 — Building the suite (Part 2)

- **Tool:** Claude Code (CLI)
- **Led to commits:**
  - `a3ff410` — Add code rules to CLAUDE.md (prompt 4)
  - `713befe` — Add project infrastructure (prompts 1–5)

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

### Prompt 6
```
lets get back to the planning the ui tests must to be part of the sanity tests
lets create a plan for the tests we are gonna to implement
```

**Outcome:** Claude proposed a test-case list per set and layer (sanity API + UI, progression API + UI), with UI
cases counted against the limit of 10.

### Prompt 7
```
lets talk first about the sanity
```

**Outcome:** Claude narrowed sanity to 3 UI journeys + 4 API checks, dropping the guest API order (covered by the
guest UI journey).

### Prompt 8
```
i think we should have a sanity ui before everything that open the website and validate itd works - the pages elements and basic functionallity
```

**Outcome:** Claude proposed a "storefront loads" UI test (home page, product list, search, product page, sign-in
form), merging the earlier search test into it, and explained that tests run in parallel, so it's not strictly
"first" unless gated as its own CI step.

### Prompt 9
```
lets start with defining the sanity tests we need in this project both ui and api
```

**Outcome:** Claude wrote the sanity test cases (3 UI, 4 API) with steps and expected results in
`docs/test-cases.md`.

### Prompt 10
```
ok listen 
i think we need to go through the tests plan
```

**Outcome:** Claude started a section-by-section review of `TEST_PLAN.md`, beginning with the risks.

### Prompt 11
```
lets define the sanity tests we want to run on this website
should be combination of ui and api
lets start from the very basic like checking the ui website is displayed on home screen with products, filters, menu and buttons something like that
in addition yesy that checks the api is available to use 
for example what do you think?
```

**Outcome:** Claude proposed starting sanity with two basic checks, a home-screen UI check and an API availability
check, before the purchase journeys.

### Prompt 12
```
ok great i like the is displayed content to check 
for the first ui test - s ui 1 please remove the go to sign in - this functionallity will be checked in the next sanity ui test
for the second ui sanity - 
before buying a product - this test goal is to check the register user form and login user is really working 
this test should open the sign in menu, make sure sign in menu is valid, then click register your account and make sure the Customer registration page is valid, 
create a user according to the insructions and after it sign in with the new user and make sure the website is logged in 
start editing the tests and lets talk about the third sanity ui test after
```

**Outcome:** Claude checked the live login and registration pages, then rewrote S-UI-1 (home screen displayed, no
sign-in step) and S-UI-2 (register and sign in) in `docs/test-cases.md`; S-UI-3 left to be defined.

### Prompt 13
```
the third test goal is to perform a full item buy - create as init for the test a user using the api, 
as a guest add an item to the cart, the number icon is now 1, moving to cart page, continue to checkout and sign in with the init user
we make sure the guest cart is now the user cart and nothing was missed and we continue until full buy
```

**Outcome:** Claude walked the whole flow on the live site, then wrote S-UI-3 (guest cart carries over after sign-in,
then full purchase) in `docs/test-cases.md`. Found: the cart survives sign-in; the address is pre-filled from the
profile; confirming payment is a two-click flow ("Payment was successful", then "Thanks for your order! Your
invoice number is …").

### Prompt 14
```
put guest checkout in progression, and yes the the goal for S-UI-3 is to check  what the customer sees and if it thr right number
```

**Outcome:** Guest checkout UI test recorded under Progression in `docs/test-cases.md`; S-UI-3's goal stated as
"what the customer sees and that the numbers are right", with the order amount left to S-API-4.

### Prompt 15
```
lets define the sanity api tests
```

**Outcome:** Claude checked the real API response shapes (catalog, cart, order) and wrote 5 sanity API tests in
`docs/test-cases.md`: API availability (3 endpoints), catalog, register/login, cart, order total.

### Prompt 16
```
that looks good 
before implementing 
update the test-cases.md according what we have talked about 
and get back to me for planning the progression
```

**Outcome:** `docs/test-cases.md` tidied: sanity overview table in run order, general rules, UI budget tracker, setup
line per test. Claude then moved on to progression planning.

### Prompt 17
```
save until here, commit and push
```

**Outcome:** Committed the sanity test cases and the log, and pushed.
