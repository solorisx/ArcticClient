"""User subscriptions."""

from pydantic import Field

from arcticlink.models._base import Envelope, Items, OpenEnum, ResponseModel, UtcDatetime


class SubscriptionStore(OpenEnum):
    """Store where a subscription was purchased."""

    STORE_UNKNOWN = "STORE_UNKNOWN"
    GOOGLE_PLAY_STORE = "GOOGLE_PLAY_STORE"
    POLAR_BETA = "POLAR_BETA"
    APPLE_APP_STORE = "APPLE_APP_STORE"


class SubscriptionStatus(OpenEnum):
    """Status of a subscription."""

    STATUS_UNKNOWN = "STATUS_UNKNOWN"
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"
    PAUSED = "PAUSED"
    IN_GRACE_PERIOD = "IN_GRACE_PERIOD"
    IN_BILLING_RETRY = "IN_BILLING_RETRY"
    EXPIRED = "EXPIRED"


class Entitlement(ResponseModel):
    """Something a subscription product gives access to."""

    name: str | None = None


class SubscriptionEvent(ResponseModel):
    """Event in the history of a subscription."""

    event: str | None = None
    generated_by: str | None = None
    created_at: UtcDatetime | None = None


class SubscriptionProduct(ResponseModel):
    """A subscription product."""

    subscription_product_name: str | None = None
    entitlements: Items[Entitlement] = Field(default_factory=list[Entitlement])


class SubscriptionPlan(ResponseModel):
    """Product, duration and store of a subscription."""

    subscription_product: SubscriptionProduct | None = None
    duration: str | None = None
    """ISO 8601 duration, for example ``P1M``. Kept as text because months have no fixed length."""

    store: SubscriptionStore | None = None


class UserSubscription(ResponseModel):
    """A subscription owned by the user."""

    subscription_plan: SubscriptionPlan | None = None
    status: SubscriptionStatus | None = None
    purchased_at: UtcDatetime | None = None
    expires_at: UtcDatetime | None = None
    created_at: UtcDatetime | None = None
    modified_at: UtcDatetime | None = None
    is_free_trial: bool | None = None
    event_logs: Items[SubscriptionEvent] = Field(default_factory=list[SubscriptionEvent])


class UserSubscriptions(Envelope):
    """Container for subscriptions."""

    wrapped_key = "userSubscriptions"

    user_subscriptions: Items[UserSubscription] = Field(default_factory=list[UserSubscription])


class SubscriptionsResponse(Envelope):
    """Response of ``GET /subscriptions``."""

    wrapped_key = "userSubscriptions"

    user_subscriptions: UserSubscriptions | None = None
