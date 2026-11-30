# Session 02 — Exploring the app and API, writing the test plan

- **Tool:** Claude Code (CLI)
- **Led to commits:**
  - `a66f66b` — Add exploration notes for the app and API (prompts 1–2, 6–7)
  - Next commit "Add test plan" (prompts 3–25; referenced in that commit's message)

## Prompts (unedited)

### Prompt 1
```
yes start exploring the app and api while i am exploring it manually 
after you finish get back to me and we will create the test plan
```

**Outcome:** Claude explored the OpenAPI spec, made live API calls (catalog, auth, cart, payment, checkout,
authorization) and inspected the frontend bundle for routes and `data-test` locators. Found 5 suspected defects
(out-of-stock purchasable, unknown payment method accepted, cart not cleared after checkout, null payment method
on invoice, possible unauthenticated brand creation).

### Prompt 2
```
yes save the exploration notes to docs
```

**Outcome:** Findings saved to `docs/exploration-notes.md` (demo account passwords deliberately left out).

### Prompt 3
```
let's create the test plan
from what i have seen during exploring the application - 
this is an online shop for buying work tools
classic online store
main page with all the items, sort and filters, sign in user, item page with description and price,contact, cart page and buying procedure.
the API contains all the functionallity required for the website with classic get, put, delete, post etc..
lets plan together the creation of the test plan
```

**Outcome:** Claude proposed a draft ranked risk list, a draft of 10 UI tests, and out-of-scope items, then opened a
4-question dialog (stack, dashboard, known-bug handling, progression trigger). The user rejected the dialog.

### Prompt 4
```
lets go over step by step
i likes your risks list - this is actually the things i also thought about, do you have more ideas that you think is important?
```

**Outcome:** Claude suggested extra risks: discount/price consistency, valid addresses blocked by validation,
duplicate orders, session expiry mid-purchase, guest cart lost on login, rentals pricing, password reset,
input safety, and an environment health check (for Approach).

### Prompt 5
```
2 is importand, 
session expired also and cart loss also
```

**Outcome:** Ranked list updated to 10 risks with "valid customers blocked by address validation" (#2),
"cart lost when guest signs in" (#4) and "session expires mid-purchase" (#5).

### Prompt 6
```
where you see that the session timeout is 5 min?
```

**Outcome:** Claude corrected itself: the 5 minutes is the access-token lifetime (`expires_in: 300`), not the session.
Inspecting the frontend showed it silently refreshes expired tokens via `GET /users/refresh`. Risk reworded to
"session renewal fails / customer logged out mid-purchase".

### Prompt 7
```
yes keep it and fix the notes
```

**Outcome:** Risk kept with corrected wording; `docs/exploration-notes.md` updated to distinguish token lifetime from session.

### Prompt 8
```
lets talk about the Scope and layer in general 
not specific test yet - this is the basic of our planning!
explain simple - what, layer and reason
```

**Outcome:** Claude had jumped ahead to specific tests (S1–S3, P1–P6); it stepped back and gave a general
"area / layer / reason" table with the rule: API for depth, UI for key journeys, both for the most critical flows.

### Prompt 9
```
and dont forget the ranking
```

**Outcome:** Scope table re-ordered by the agreed risk ranking; ranking also drives sanity content, UI slots and what drops first.

### Prompt 10
```
yes lets move to out of scope
```

**Outcome:** Claude proposed an out-of-scope list grouped by reason.

### Prompt 11
```
admin panel and report
favorite and compare is nice to have but for the test limitation ui its not must to test right now 
chat assistant and live shop activity - nice to have features
localiztion test - for deep test the translation we need to store a file with all the expected translations for all options and all text element - out of scope for now
performance and load tests - as mentioned not to test in the brief
security of the website, users data and payment
other browsers and mobile testing - not for now
what do you think about it?
```

**Outcome:** Claude agreed and suggested splitting security: deep security/penetration testing out of scope, basic
access checks (risks 6, 8, 9) stay in scope. Asked about the remaining items from its own list.

### Prompt 12 (interrupted)
```
i agree regarding the security split you suggest, 
about the other out of scopes things that in your list
```

### Prompt 13
```
i agree regarding the security split you suggest, 
about the other out of scopes things that in your list
you can add the password reset, real payment
```

**Outcome:** Final out-of-scope list agreed (9 items).

### Prompt 14
```
yes lets move to the approach
```

**Outcome:** Claude recommended Python + pytest + Playwright (+ pytest-xdist), with alternatives.

### Prompt 15
```
yes python pytest playwright, lets move to project structure
```

**Outcome:** Project structure proposed: config / src (api, pages, data) / tests (api, ui); sets by marker, Page Objects, fixtures, env-var config.

### Prompt 16
```
yes lets move to test data strategy
```

**Outcome:** Test data strategy proposed: own data per test, no demo accounts (so no secrets), runtime catalog lookup,
assert rules not counts, fixed valid addresses, fresh tokens, no-cleanup limitation.

### Prompt 17
```
that good - keep all the things simple do not forget it - the main goal of us now is to test customer side
```

**Outcome:** Rule added to CLAUDE.md. Parallel runs and environments proposed (xdist -n 4, BASE_URL/API_URL, health check, no retries).

### Prompt 18
```
great 
lets talk more about the multiple envs
```

**Outcome:** Named environments (`prod` default, `local` Docker copy) in one config file, selected via `TEST_ENV`, with URL override; manual CI run picks the environment.

### Prompt 19
```
yes, lets move to CI pipeline and dashboard
```

**Outcome:** One workflow, two jobs (sanity / progression); Allure Report on GitHub Pages with history.

### Prompt 20
```
ok regarding the ci piplines - when it runs i think both sanity and progression for each pull request it will run sanity and progression - what do you think?
```

**Outcome:** Agreed. To avoid running sanity twice: push → sanity, pull request → progression, nightly → both, manual → choose.

### Prompt 21
```
get and regarding the steps inside the action lets talk about it
```

**Outcome:** Job steps detailed (checkout, cached Python, Chromium only, health check, run, save evidence, build report with history, publish), plus timeout and queued publishing.

### Prompt 22
```
great that good - just to make sure the run tests is running according to the user right? because it says sanity
```

**Outcome:** Clarified the marker is not hard-coded: chosen per trigger, and via `test_set` / `environment` inputs on manual runs.

### Prompt 23
```
yes lets move to known bugs - for now i dont have known issues or something
```

**Outcome:** Claude proposed `xfail(strict=True)` for confirmed bugs plus `docs/known-bugs.md`.

### Prompt 24
```
lets skip the known issue thing for now - if all pass is green, fail is red
```

**Outcome:** Known-bug handling dropped: pass = green, fail = red. Claude wrote the first version of `TEST_PLAN.md`.

### Prompt 25
```
commit and push the test plan
```

**Outcome:** Committed in two steps — exploration notes (`a66f66b`), then the test plan with this log — and pushed.
