import base64
import logging
import os
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

import requests

from django.core.cache import cache
from django.utils import timezone


logger = logging.getLogger(__name__)


class DarajaError(Exception):
    """Raised when a Daraja API operation fails."""


def get_daraja_config():
    environment = os.getenv("DARAJA_ENVIRONMENT", "sandbox").lower()

    if environment not in ("sandbox", "production"):
        raise DarajaError("Invalid Daraja environment.")

    base_url = (
        "https://sandbox.safaricom.co.ke"
        if environment == "sandbox"
        else "https://api.safaricom.co.ke"
    )

    config = {
        "base_url": base_url,
        "consumer_key": os.getenv("DARAJA_CONSUMER_KEY"),
        "consumer_secret": os.getenv("DARAJA_CONSUMER_SECRET"),
        "shortcode": os.getenv("DARAJA_BUSINESS_SHORTCODE"),
        "till_number": os.getenv("DARAJA_TILL_NUMBER"),
        "passkey": os.getenv("DARAJA_PASSKEY"),
        "transaction_type": os.getenv(
            "DARAJA_TRANSACTION_TYPE",
            "CustomerBuyGoodsOnline",
        ),
        "callback_url": os.getenv("DARAJA_CALLBACK_URL"),
    }

    required = [
        "consumer_key",
        "consumer_secret",
        "shortcode",
        "passkey",
        "callback_url",
    ]

    missing = [key for key in required if not config.get(key)]

    if missing:
        raise DarajaError(
            "Daraja configuration is incomplete: "
            + ", ".join(missing)
        )

    if config["transaction_type"] == "CustomerBuyGoodsOnline":
        if not config["till_number"]:
            raise DarajaError(
                "A Till number is required for Buy Goods payments."
            )

    return config


def get_access_token():
    cached_token = cache.get("daraja_access_token")

    if cached_token:
        return cached_token

    config = get_daraja_config()

    try:
        response = requests.get(
            f"{config['base_url']}/oauth/v1/generate",
            params={"grant_type": "client_credentials"},
            auth=(
                config["consumer_key"],
                config["consumer_secret"],
            ),
            timeout=20,
        )

        response.raise_for_status()
        data = response.json()

        token = data.get("access_token")

        if not token:
            raise DarajaError("Daraja did not return an access token.")

        expires_in = int(data.get("expires_in", 3599))

        # Refresh slightly before actual expiry.
        cache.set(
            "daraja_access_token",
            token,
            timeout=max(expires_in - 60, 60),
        )

        return token

    except requests.RequestException as exc:
        logger.exception("Daraja OAuth request failed.")
        raise DarajaError("Could not authenticate with M-Pesa.") from exc


def normalize_phone_number(phone):
    phone = "".join(
        character for character in str(phone)
        if character.isdigit()
    )

    if phone.startswith("0") and len(phone) == 10:
        phone = "254" + phone[1:]

    elif phone.startswith("7") or phone.startswith("1"):
        if len(phone) == 9:
            phone = "254" + phone

    if len(phone) != 12 or not phone.startswith("254"):
        raise DarajaError(
            "Enter a valid Kenyan phone number, e.g. 0712345678."
        )

    return phone


def generate_stk_password(shortcode, passkey, timestamp):
    raw_password = f"{shortcode}{passkey}{timestamp}"

    return base64.b64encode(
        raw_password.encode("utf-8")
    ).decode("utf-8")


def initiate_stk_push(payment):
    config = get_daraja_config()
    token = get_access_token()

    phone = normalize_phone_number(payment.phone_number)

    amount = int(
        Decimal(payment.amount).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP,
        )
    )

    if amount < 1:
        raise DarajaError("Payment amount must be at least KSh 1.")

    timestamp = timezone.localtime().strftime("%Y%m%d%H%M%S")

    password = generate_stk_password(
        config["shortcode"],
        config["passkey"],
        timestamp,
    )

    if config["transaction_type"] == "CustomerBuyGoodsOnline":
        party_b = config["till_number"]
    else:
        party_b = config["shortcode"]

    payload = {
        "BusinessShortCode": config["shortcode"],
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": config["transaction_type"],
        "Amount": amount,
        "PartyA": phone,
        "PartyB": party_b,
        "PhoneNumber": phone,
        "CallBackURL": config["callback_url"],
        "AccountReference": f"CIPHER-{str(payment.public_id)[:12]}",
        "TransactionDesc": "CipherCare Clinic Payment",
    }

    try:
        response = requests.post(
            f"{config['base_url']}/mpesa/stkpush/v1/processrequest",
            json=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            timeout=30,
        )

        response.raise_for_status()
        data = response.json()

        if data.get("ResponseCode") != "0":
            raise DarajaError(
                data.get(
                    "ResponseDescription",
                    "M-Pesa did not accept the payment request.",
                )
            )

        return data

    except requests.RequestException as exc:
        logger.exception("Daraja STK Push request failed.")
        raise DarajaError(
            "Unable to contact M-Pesa. Please try again."
        ) from exc
