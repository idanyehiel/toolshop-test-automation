"""Cart contents and quantities (plan risks 3, 4). Carts need no login: the cart id is the key."""
from playwright.sync_api import APIResponse

from src.api.base import BaseApi


class CartsApi(BaseApi):
    def create(self) -> APIResponse:
        """Creates an empty cart."""
        return self.request.post("/carts")

    def create_id(self) -> str:
        """Creates an empty cart and returns its id."""
        return self.expect_json(self.create(), 201, "Cart creation")["id"]

    def get(self, cart_id: str) -> APIResponse:
        """Cart contents."""
        return self.request.get(f"/carts/{cart_id}")

    def add_item(self, cart_id: str, product_id: str, quantity: int = 1) -> APIResponse:
        """Adds a product; adding the same product again increases its quantity."""
        return self.request.post(f"/carts/{cart_id}", data={"product_id": product_id, "quantity": quantity})

    def update_quantity(self, cart_id: str, product_id: str, quantity: int) -> APIResponse:
        """Sets the quantity of a product already in the cart."""
        return self.request.put(
            f"/carts/{cart_id}/product/quantity", data={"product_id": product_id, "quantity": quantity}
        )

    def remove_item(self, cart_id: str, product_id: str) -> APIResponse:
        """Removes a product from the cart."""
        return self.request.delete(f"/carts/{cart_id}/product/{product_id}")
