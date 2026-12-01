"""Test data. Everything a test creates is unique, so parallel workers and concurrent CI runs never collide."""
import uuid

TEST_DATA_PREFIX = "qa-auto-"


def unique_id() -> str:
    """Short random id that makes test data unique per test, worker and run."""
    return uuid.uuid4().hex[:12]


# Checkout rejects addresses whose city, country and postcode don't match; this one comes from the postcode lookup.
VALID_ADDRESS = {
    "street": "Lesingel",
    "house_number": "8",
    "city": "Steensel",
    "state": "Noord-Holland",
    "country": "NL",
    "postal_code": "1012AB",
}

# Payment is simulated on this site; not a real card.
CREDIT_CARD = {
    "payment_method": "credit-card",
    "payment_details": {
        "credit_card_number": "0000-0000-0000-0000",
        "expiration_date": "12/2035",
        "cvv": "123",
        "card_holder_name": "Qa Auto",
    },
}


def new_user() -> dict:
    """Registration payload for a brand-new customer (recognizable prefix, meets the password policy)."""
    uid = unique_id()
    return {
        "first_name": "Qa",
        "last_name": f"Auto {uid}",
        "email": f"{TEST_DATA_PREFIX}{uid}@example.com",
        "password": f"Qa!{uid}Aa1",
        "dob": "1990-01-01",
        "phone": "0612345678",
        "address": dict(VALID_ADDRESS),
    }


def new_guest() -> dict:
    """Guest checkout details (no account)."""
    uid = unique_id()
    return {
        "guest_email": f"{TEST_DATA_PREFIX}guest-{uid}@example.com",
        "guest_first_name": "Qa",
        "guest_last_name": f"Guest {uid}",
    }


def new_contact_message() -> dict:
    """A contact-form message from a visitor who is not logged in."""
    uid = unique_id()
    return {
        "name": f"Qa Auto {uid}",
        "email": f"{TEST_DATA_PREFIX}contact-{uid}@example.com",
        "subject": "webmaster",
        "message": f"Automated test message {uid}. Please ignore — sent by the Toolshop test suite.",
    }
