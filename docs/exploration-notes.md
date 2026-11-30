# Exploration Notes — Toolshop

Findings from exploring the Toolshop API (via its OpenAPI spec and live calls) and the web app's frontend bundle,
done before writing the test plan. These notes are the evidence behind the risks and choices in `TEST_PLAN.md`.

- Web app: https://practicesoftwaretesting.com
- API: https://api.practicesoftwaretesting.com
- Swagger UI: https://api.practicesoftwaretesting.com/api/documentation
- OpenAPI spec (JSON): https://api.practicesoftwaretesting.com/docs?api-docs.json

Exploration was done with light, sequential traffic only (no load). Typical API response time: ~0.3 s.

---

## 1. Application overview

### API surface (Toolshop API v5.0.0, 87 operations)
| Area | Endpoints (main) | Auth |
|---|---|---|
| Products | `GET /products` (filters: `by_brand`, `by_category`, `is_rental`, `between`, `sort`, `page`), `GET /products/{id}`, `/products/{id}/related`, `/products/search?q=` | Public reads |
| Categories / Brands | `GET /categories`, `/categories/tree`, `/brands`, search endpoints | Public reads |
| Users | `POST /users/register`, `POST /users/login`, `GET /users/me`, `/users/refresh`, `/users/logout`, `/users/change-password`, `/users/forgot-password` | Mixed |
| Cart | `POST /carts`, `POST /carts/{id}` (add item), `GET /carts/{id}`, `PUT /carts/{id}/product/quantity`, `DELETE /carts/{id}/product/{productId}` | **No auth** (cart id is the key) |
| Payment | `POST /payment/check` | Public |
| Checkout / Invoices | `POST /invoices` (logged in), `POST /invoices/guest`, `GET /invoices`, `GET /invoices/{id}`, PDF download | Auth (except guest) |
| Other | favorites, contact messages (+file attach), product specs, postcode lookup, admin reports, TOTP (2FA), SSE sales stream | Mixed |

- The spec lists a second server, `http://localhost:8091` → a local environment exists, so the suite's base URLs must be configurable.

### Catalog
- 50 products, 9 per page (6 pages).
- Categories: **Hand Tools** (Hammer, Hand Saw, Wrench, Screwdriver, Pliers, Chisels, Measures), **Power Tools** (Grinder, Sander, Saw, Drill), **Other** (Tool Belts, Storage Solutions, Workbench, Safety Gear, Fasteners).
- Brands: ForgeFlex Tools, MightyCraft Hardware.
- 3 rental products (Excavator, Bulldozer, Crane).
- Product fields: `id, name, description, price, is_location_offer, is_rental, co2_rating, in_stock, is_eco_friendly, product_image, category, brand`.
- Search `q=pliers` → 4 results; sort `price,asc` returns ascending prices; unknown product id → `404 {"message":"Requested item not found"}`.

### Demo accounts
- Three demo accounts exist (customer, customer2, admin); their credentials are shown on the site's login page and are intentionally **not** stored in this repo.
- The demo customer account already has **161 invoices** — it's heavily shared, so tests must never assert on its state (counts, cart, profile).

### Frontend (Angular SPA)
- Lazy-loaded modules: Products, Checkout, Auth, Contact, Privacy, Account, Admin.
- Almost every interactive element has a stable **`data-test`** attribute → robust UI locators. Examples:
  - Catalog: `search-query`, `search-submit`, `search-result-count`, `sort`, `filters`, `eco-friendly-filter`, `product-name`, `product-price`, `add-to-cart`, `out-of-stock`, `quantity`, `increase-quantity`, `add-to-favorites`, `add-to-compare`
  - Cart / checkout: `nav-cart`, `cart-quantity`, `product-quantity`, `line-price`, `cart-total`, `proceed-1/2/3`, `proceed-2-guest`, `guest-email`, `street`, `city`, `state`, `country`, `postal`, `payment-method`, `finish`, `payment-success-message`, `payment-error-message`
  - Auth: `email`, `password`, `login-submit`, `login-error`, `register-form`, `register-submit`, field `*-error` ids
  - Navigation: `nav-sign-in`, `nav-sign-out`, `nav-my-invoices`, `nav-categories`, `nav-rentals`, `language-select`
- The checkout address form auto-fills via postcode lookup (country + postcode + house number).

---

## 2. Observed behavior of the critical flows

### Registration & login
- Register with a unique email → `201`, returns the user.
- Duplicate email → `409 {"email":["A customer with this email address already exists."]}`.
- Password policy enforced (`422`): min 8 chars, upper + lower case, a symbol, a number.
- Login → `access_token` (JWT), `token_type: bearer`, **`expires_in: 300`** — the *access token* lives 5 minutes.
  This is not the user's session length: the frontend's auth service checks the token's `exp` and, when expired,
  silently calls `GET /users/refresh` to get a new token. Not yet verified: whether refresh still works after the
  token has expired, how long that refresh window is, and what happens to the cart/checkout when refresh fails.
- Wrong password → `401`; `GET /users/me` without a token → `401`.

### Cart
- Cart creation needs no login; adding the same product again **accumulates** quantity.
- Quantity `0` or negative → `422 "The quantity field must be at least 1."`
- Quantity update via `PUT /carts/{id}/product/quantity` works.

### Payment check
- Valid credit card → `200 "Payment was successful"`.
- Invalid card number / CVV / empty holder / expired date → `422` with per-field errors.

### Checkout (invoice)
- **Address is validated server-side**: city/country/postcode must belong together, otherwise
  `422 "The billing_country does not match the entered address. The city does not belong to the selected country."`
  Fictional addresses fail; an address taken from `GET /postcode-lookup?country=NL&postcode=1012AB` works.
- Logged-in checkout → `201`, invoice `AWAITING_FULFILLMENT`; total was correct (5 × 14.15 + 12.01 + 14.24 = **97.00**).
- Guest checkout (`POST /invoices/guest` with guest email/name) → succeeds.

### Authorization
- Another customer requesting my invoice → `404` (ownership enforced).
- Customer token on admin-only `GET /users` → `403`.

### API quirk
- Without `Accept: application/json`, validation errors return a **302 redirect to the API root** instead of `422`.
  The API client must always send `Accept: application/json`.

---

## 3. Suspected defects / risk signals

| # | Observation | Why it matters |
|---|---|---|
| 1 | **Out-of-stock product can be added to cart and purchased** ("Long Nose Pliers", `in_stock: false`, ended up on a paid invoice). | Selling stock that doesn't exist → unfulfillable orders. |
| 2 | **`/payment/check` accepts an unknown payment method** (`"bitcoin"` → "Payment was successful"). | Payment validation bypass. |
| 3 | **Cart is not cleared or deleted after checkout** via the API; all items remain. | Possible duplicate orders if the same cart is checked out twice (not yet verified). |
| 4 | Created invoice shows **`payment_method: null`**. | Payment info missing from the order record. |
| 5 | **`POST /brands` without a token reaches field validation** (`422`, not `401`); the spec also marks product/brand/category create and update as unauthenticated. | Possible unauthenticated catalog changes. Not confirmed, to avoid polluting the shared data. |

---

## 4. Implications for the suite

- **Test data isolation:** create a fresh user per test or worker (unique email), plus fresh carts. Use demo accounts only for read-only login checks. This keeps parallel CI runs and other site users from interfering.
- **Short access-token lifetime (5 min):** API tests must acquire tokens close to use (per test or fixture), not once per run.
  Session renewal (`/users/refresh`) is a risk area of its own: a silent background mechanism that could log customers out mid-purchase.
- **Valid address fixture:** use a known-valid address (or the postcode lookup) for every checkout.
- **API for breadth, UI for journeys:** API tests are cheap, fast and unlimited, so use them for validation, pricing, permissions and the suspected defects. Keep the ≤10 UI tests for critical end-to-end journeys (search/filter, add to cart, guest checkout, logged-in checkout, login, register).
- **API shortcuts in UI tests:** seed users and carts via the API so UI tests only exercise what they're meant to verify.
- **Stable locators:** use `data-test` attributes only.
- **Shared, live data:** avoid asserting exact counts that others can change (e.g. invoice totals per account); assert on data the test itself created.
- **Known bugs:** decide how tests covering suspected defects report (e.g. marked as expected failures with a reason), so a red run still means "something new broke".

## 5. Test data created during exploration
One registered test user (`qa.explore.*@example.com`), two small invoices (one logged-in, one guest) and two carts.
