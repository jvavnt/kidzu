import hashlib
import hmac
from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import settings

LEMONSQUEEZY_API_BASE = "https://api.lemonsqueezy.com/v1"


def is_configured() -> bool:
    return bool(
        settings.LEMONSQUEEZY_API_KEY
        and settings.LEMONSQUEEZY_STORE_ID
        and settings.LEMONSQUEEZY_VARIANT_ID
    )


async def create_checkout_url(parent_id: str, parent_email: str) -> str:
    """Create a hosted LemonSqueezy checkout and return its URL.

    Raises a 503 with a clear message when LemonSqueezy env vars aren't
    configured yet, instead of crashing on a None API key.
    """
    if not is_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Subscriptions are not configured yet. Set LEMONSQUEEZY_API_KEY, "
            "LEMONSQUEEZY_STORE_ID and LEMONSQUEEZY_VARIANT_ID to enable checkout.",
        )

    payload = {
        "data": {
            "type": "checkouts",
            "attributes": {
                "checkout_data": {
                    "email": parent_email,
                    "custom": {"parent_id": parent_id},
                }
            },
            "relationships": {
                "store": {"data": {"type": "stores", "id": settings.LEMONSQUEEZY_STORE_ID}},
                "variant": {"data": {"type": "variants", "id": settings.LEMONSQUEEZY_VARIANT_ID}},
            },
        }
    }
    headers = {
        "Authorization": f"Bearer {settings.LEMONSQUEEZY_API_KEY}",
        "Accept": "application/vnd.api+json",
        "Content-Type": "application/vnd.api+json",
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(f"{LEMONSQUEEZY_API_BASE}/checkouts", json=payload, headers=headers)

    if response.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LemonSqueezy checkout creation failed: {response.text}",
        )

    data = response.json()
    return data["data"]["attributes"]["url"]


def verify_webhook_signature(raw_body: bytes, signature_header: str | None) -> bool:
    if not settings.LEMONSQUEEZY_WEBHOOK_SECRET or not signature_header:
        return False
    digest = hmac.new(
        settings.LEMONSQUEEZY_WEBHOOK_SECRET.encode("utf-8"), raw_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(digest, signature_header)


def extract_event_name(payload: dict[str, Any]) -> str | None:
    return payload.get("meta", {}).get("event_name")


def extract_parent_id(payload: dict[str, Any]) -> str | None:
    return payload.get("meta", {}).get("custom_data", {}).get("parent_id")


def extract_subscription_attributes(payload: dict[str, Any]) -> dict[str, Any]:
    data = payload.get("data", {})
    return {
        "id": data.get("id"),
        **data.get("attributes", {}),
    }
