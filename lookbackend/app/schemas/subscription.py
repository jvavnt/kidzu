from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.subscription import SubscriptionStatus


class SubscriptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    plan: str
    status: SubscriptionStatus
    current_period_end: datetime | None


class CheckoutResponse(BaseModel):
    checkout_url: str
