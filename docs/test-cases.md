# Test Cases

The test cases the suite implements, per set and layer. Risk numbers refer to the ranked risks in
[TEST_PLAN.md](../TEST_PLAN.md).

**UI test budget: 10 in total** (each parametrized variant counts). Used so far: **4**: 3 in sanity, 1 in progression.

**General rules for every test**
- Nothing is shared between tests: each test creates the customer and cart it needs, with unique data.
- Products are looked up at runtime; expected values are calculated from the catalog, never hard-coded.
- Exact counts (products, categories, invoices) are never asserted: the site is shared and the catalog can change.
- A test checks one thing, and its name says which.

## Sanity

Answers one question: **can a customer find a product and buy it?** Runs on every push; target under 1 minute.
The tests go from the most basic (the site and API are up) to the full purchase.

| ID | Test | Layer |
|---|---|---|
| S-UI-1 | Home screen is displayed | UI |
| S-API-1 | Public API is available | API |
| S-UI-2 | Customer can register and sign in | UI |
| S-API-2 | Catalog lists products and a product's details load | API |
| S-API-3 | A new customer can register and log in | API |
| S-API-4 | Adding a product puts it in the cart | API |
| S-API-5 | Order total equals the cart contents | API |
| S-UI-3 | Guest cart carries over to a signed-in customer, who completes the purchase | UI |

### UI

#### S-UI-1 · Home screen is displayed — risk 7
No setup. Only looks (nothing is changed), apart from opening a search result.

| Step | Expected |
|---|---|
| Open the home page | Menu is visible: Home, Categories, Rentals, Contact, Sign in, language selector |
| Look at the product list | Products are shown, each with a name, price and image; sort, filters and search box and button are visible |
| Search for a product name taken from the catalog | Every result's name contains the search term |
| Open a product from the results | The product page shows its name, price, quantity and "Add to cart" |

#### S-UI-2 · Customer can register and sign in — risks 6, 7
No setup: the test creates the user itself through the form.

| Step | Expected |
|---|---|
| Click "Sign in" in the menu | The login page is displayed: email and password fields, Login button, "Register your account" and "Forgot your Password?" links |
| Click "Register your account" | The "Customer registration" page is displayed: first name, last name, date of birth, country, postcode, house number, street, city, state, phone, email, password and the Register button |
| Fill in the form with a new, unique customer: valid data and a password that follows the on-page rules; the country, postcode and house number fill in street, city and state automatically | Street, city and state are filled in automatically |
| Click Register | The login page is shown |
| Sign in with the new email and password | The account page opens; the menu shows the customer's name and "Sign out"; "Sign in" is gone |

#### S-UI-3 · Guest cart carries over to a signed-in customer, who completes the purchase — risks 1, 3, 4, 6
Goal: check what the customer sees, and that the numbers are right (cart icon, unit price, line price, total). The order amount itself is checked by S-API-5.
Setup: a new customer is registered through the API (with a valid address in the profile). The browser starts as a guest.

| Step | Expected |
|---|---|
| Open an in-stock product from the home page and click "Add to cart" | The cart icon shows 1 |
| Open the cart page | The cart lists that product with quantity 1; the unit price, line price and cart total all equal the product price |
| Click "Proceed to checkout" | The sign-in step is shown |
| Sign in with the API-created customer | Checkout continues at the next step as that customer; the cart icon still shows 1 and the cart still holds the same product at the same total — the guest cart became the customer's cart |
| Continue to the billing address step | The customer's address is filled in |
| Continue to the payment step, choose Credit Card and enter valid card details, then confirm | "Payment was successful" is shown |
| Confirm the order | "Thanks for your order! Your invoice number is …" is shown with an invoice number; the cart icon disappears |

### API (5)

#### S-API-1 · Public API is available — risk 7
No setup. One test, run once for each of the three public endpoints.

| Request | Expected |
|---|---|
| `GET /products` | 200; JSON with a non-empty `data` list |
| `GET /categories/tree` | 200; a non-empty list of categories |
| `GET /brands` | 200; a non-empty list of brands |

#### S-API-2 · Catalog lists products and a product's details load — risk 7
No setup.

| Step | Expected |
|---|---|
| `GET /products` | 200; every product has an id, name and price |
| `GET /products/{id}` for the first product | 200; the same id, name and price as in the list |

#### S-API-3 · A new customer can register and log in — risk 6
No setup: the test registers the customer itself.

| Step | Expected |
|---|---|
| `POST /users/register` with a unique customer | 201 |
| `POST /users/login` with that email and password | 200; an access token is returned |
| `GET /users/me` with the token | 200; the email is the registered one |

#### S-API-4 · Adding a product puts it in the cart — risk 3
Setup: a new, empty cart.

| Step | Expected |
|---|---|
| Create a cart and add an in-stock product with quantity 2 | 200 |
| `GET /carts/{id}` | The cart has exactly one item: that product, quantity 2 |

#### S-API-5 · Order total equals the cart contents — risk 1
Setup: a new customer, and a cart with two in-stock products at quantities 1 and 2.

| Step | Expected |
|---|---|
| `POST /invoices` with a valid address and a credit card | 201 |
| `GET /invoices/{id}` | Total = Σ (price × quantity), calculated from the catalog prices and rounded to 2 decimals; the order has exactly those two lines with the right products and quantities |

## Progression

_To be defined. Decided so far:_

- **P-UI · Guest buys a product** — add to cart → cart → continue as a guest (email, name) → address → card → order
  confirmation with an invoice number. Covers the guest checkout path (`/invoices/guest`), which sanity does not.
