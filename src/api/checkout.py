"""Payment check, address lookup and placing orders (plan risks 1, 2, 8)."""
from playwright.sync_api import APIResponse

from src.api.base import BaseApi
from src.data.factories import CREDIT_CARD, VALID_ADDRESS


def _invoice_payload(cart_id: str, address: dict, payment: dict) -> dict:
    """Builds the checkout request body from a cart, an address and payment data."""
    return {
        "cart_id": cart_id,
        "billing_street": address["street"],
        "billing_city": address["city"],
        "billing_state": address["state"],
        "billing_country": address["country"],
        "billing_postal_code": address["postal_code"],
        **payment,
    }


class CheckoutApi(BaseApi):
    def check_payment(self, payment: dict = CREDIT_CARD) -> APIResponse:
        """Validates payment details."""
        return self.request.post("/payment/check", data=payment)

    def postcode_lookup(self, country: str, postcode: str) -> APIResponse:
        """Address for a country and postcode."""
        return self.request.get("/postcode-lookup", params={"country": country, "postcode": postcode})

    def create_invoice(
        self, token: str | None, cart_id: str, address: dict = VALID_ADDRESS, payment: dict = CREDIT_CARD
    ) -> APIResponse:
        """Places an order as a logged-in customer."""
        return self.request.post(
            "/invoices", data=_invoice_payload(cart_id, address, payment), headers=self.auth(token)
        )

    def create_guest_invoice(
        self, guest: dict, cart_id: str, address: dict = VALID_ADDRESS, payment: dict = CREDIT_CARD
    ) -> APIResponse:
        """Places an order without an account."""
        return self.request.post("/invoices/guest", data={**_invoice_payload(cart_id, address, payment), **guest})

    def list_invoices(self, token: str | None) -> APIResponse:
        """Orders of the logged-in customer."""
        return self.request.get("/invoices", headers=self.auth(token))

    def get_invoice(self, token: str | None, invoice_id: str) -> APIResponse:
        """An order by id."""
        return self.request.get(f"/invoices/{invoice_id}", headers=self.auth(token))
