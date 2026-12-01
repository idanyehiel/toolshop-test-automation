"""Product discovery and catalog write access (plan risks 7, 9)."""
from playwright.sync_api import APIResponse

from src.api.base import BaseApi


class ProductsApi(BaseApi):
    def list_products(self, **params) -> APIResponse:
        """Product list; params: by_brand, by_category, is_rental, between, sort, page."""
        return self.request.get("/products", params=params)

    def get(self, product_id: str) -> APIResponse:
        """A product by id."""
        return self.request.get(f"/products/{product_id}")

    def related(self, product_id: str) -> APIResponse:
        """Products related to the given one."""
        return self.request.get(f"/products/{product_id}/related")

    def search(self, query: str, **params) -> APIResponse:
        """Products matching a search query."""
        return self.request.get("/products/search", params={"q": query, **params})

    def list_categories(self) -> APIResponse:
        """Category tree."""
        return self.request.get("/categories/tree")

    def list_brands(self) -> APIResponse:
        """All brands."""
        return self.request.get("/brands")

    def get_in_stock(self, count: int = 1) -> list[dict]:
        """Purchasable products looked up at runtime, since the catalog may change."""
        products = self.expect_json(self.list_products(page=1), 200, "Product list")["data"]
        purchasable = [product for product in products if product["in_stock"] and not product["is_rental"]]
        assert len(purchasable) >= count, f"Need {count} in-stock products, found {len(purchasable)}"
        return purchasable[:count]

    def create_product(self, product: dict, token: str | None = None) -> APIResponse:
        """Creates a product; must be refused without admin rights."""
        return self.request.post("/products", data=product, headers=self.auth(token))

    def update_product(self, product_id: str, product: dict, token: str | None = None) -> APIResponse:
        """Updates a product; must be refused without admin rights."""
        return self.request.put(f"/products/{product_id}", data=product, headers=self.auth(token))

    def create_brand(self, brand: dict, token: str | None = None) -> APIResponse:
        """Creates a brand; must be refused without admin rights."""
        return self.request.post("/brands", data=brand, headers=self.auth(token))

    def create_category(self, category: dict, token: str | None = None) -> APIResponse:
        """Creates a category; must be refused without admin rights."""
        return self.request.post("/categories", data=category, headers=self.auth(token))
