import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.db.session import get_db
from app.models.parent import Parent
from app.models.subscription import Subscription, SubscriptionStatus
from app.schemas.subscription import CheckoutResponse, SubscriptionRead
from app.services import lemonsqueezy

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])

_LEMONSQUEEZY_STATUS_MAP = {
    "on_trial": SubscriptionStatus.TRIALING,
    "active": SubscriptionStatus.ACTIVE,
    "past_due": SubscriptionStatus.PAST_DUE,
    "cancelled": SubscriptionStatus.CANCELLED,
    "expired": SubscriptionStatus.EXPIRED,
    "unpaid": SubscriptionStatus.PAST_DUE,
}


@router.get("/me", response_model=SubscriptionRead)
async def get_my_subscription(
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    subscription = db.scalar(
        select(Subscription)
        .where(Subscription.parent_id == parent.id)
        .order_by(Subscription.created_at.desc())
    )
    if subscription is None:
        return SubscriptionRead(plan="free", status=SubscriptionStatus.FREE, current_period_end=None)
    return SubscriptionRead(
        plan=subscription.plan,
        status=subscription.status,
        current_period_end=subscription.current_period_end,
    )


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(parent: Parent = Depends(get_current_parent)):
    url = await lemonsqueezy.create_checkout_url(str(parent.id), parent.email)
    return CheckoutResponse(checkout_url=url)


@router.post("/webhook", status_code=status.HTTP_204_NO_CONTENT)
async def lemonsqueezy_webhook(request: Request, db: Session = Depends(get_db)):
    raw_body = await request.body()
    signature = request.headers.get("X-Signature")

    if not lemonsqueezy.verify_webhook_signature(raw_body, signature):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook signature")

    payload = await request.json()
    event_name = lemonsqueezy.extract_event_name(payload)
    parent_id = lemonsqueezy.extract_parent_id(payload)
    attrs = lemonsqueezy.extract_subscription_attributes(payload)

    if not event_name or not parent_id:
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    try:
        parent = db.get(Parent, uuid.UUID(parent_id))
    except ValueError:
        parent = None
    if parent is None:
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    subscription = db.scalar(
        select(Subscription).where(Subscription.lemonsqueezy_subscription_id == attrs.get("id"))
    )
    if subscription is None:
        subscription = Subscription(parent_id=parent.id, lemonsqueezy_subscription_id=attrs.get("id"))
        db.add(subscription)

    subscription.lemonsqueezy_customer_id = str(attrs.get("customer_id", subscription.lemonsqueezy_customer_id))
    subscription.plan = attrs.get("variant_name", subscription.plan)
    subscription.current_period_end = attrs.get("renews_at") or subscription.current_period_end

    ls_status = attrs.get("status")
    if event_name == "subscription_cancelled":
        subscription.status = SubscriptionStatus.CANCELLED
    elif event_name == "subscription_expired":
        subscription.status = SubscriptionStatus.EXPIRED
    elif ls_status in _LEMONSQUEEZY_STATUS_MAP:
        subscription.status = _LEMONSQUEEZY_STATUS_MAP[ls_status]

    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
