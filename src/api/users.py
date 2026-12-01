"""Sign-up, login, session renewal and account access (plan risks 5, 6)."""
from playwright.sync_api import APIResponse

from src.api.base import BaseApi


class UsersApi(BaseApi):
    def register(self, user: dict) -> APIResponse:
        """Registers a new customer."""
        return self.request.post("/users/register", data=user)

    def register_id(self, user: dict) -> str:
        """Registers a new customer and returns its id."""
        return self.expect_json(self.register(user), 201, "Registration")["id"]

    def login(self, email: str, password: str) -> APIResponse:
        """Logs in with email and password."""
        return self.request.post("/users/login", data={"email": email, "password": password})

    def get_token(self, email: str, password: str) -> str:
        """Logs in and returns a fresh access token."""
        return self.expect_json(self.login(email, password), 200, "Login")["access_token"]

    def me(self, token: str | None) -> APIResponse:
        """Profile of the logged-in customer."""
        return self.request.get("/users/me", headers=self.auth(token))

    def refresh(self, token: str | None) -> APIResponse:
        """Renews the access token (the old token stops working)."""
        return self.request.get("/users/refresh", headers=self.auth(token))

    def logout(self, token: str | None) -> APIResponse:
        """Logs out and invalidates the token."""
        return self.request.get("/users/logout", headers=self.auth(token))

    def list_all(self, token: str | None) -> APIResponse:
        """Admin-only user list; used to check that customers are blocked."""
        return self.request.get("/users", headers=self.auth(token))

    def get_user(self, token: str | None, user_id: str) -> APIResponse:
        """A user by id; used to check customers can't read other accounts."""
        return self.request.get(f"/users/{user_id}", headers=self.auth(token))
