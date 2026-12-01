"""Contact form (plan risk 10)."""
from playwright.sync_api import APIResponse

from src.api.base import BaseApi


class ContactApi(BaseApi):
    def send_message(self, message: dict) -> APIResponse:
        """Sends a contact-form message as a visitor."""
        return self.request.post("/messages", data=message)
