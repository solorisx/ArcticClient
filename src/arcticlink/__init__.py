"""Independent Python SDK for the Polar AccessLink Dynamic API v4.

This project is not affiliated with or endorsed by Polar Electro Oy.
"""

from arcticlink import models
from arcticlink._async.auth import (
    AsyncInMemoryTokenStore,
    AsyncOAuthClient,
    AsyncStaticToken,
    AsyncTokenManager,
    AsyncTokenProvider,
    AsyncTokenStore,
)
from arcticlink._async.client import AsyncAccessLinkClient
from arcticlink._http import RetryPolicy, __version__
from arcticlink._sync.auth import (
    InMemoryTokenStore,
    OAuthClient,
    StaticToken,
    TokenManager,
    TokenProvider,
    TokenStore,
)
from arcticlink._sync.client import AccessLinkClient
from arcticlink.errors import (
    AccessLinkError,
    APIError,
    AuthenticationError,
    BadRequestError,
    InvalidRequestError,
    NotFoundError,
    OAuthError,
    PermissionDeniedError,
    RateLimitError,
    RequestTimeoutError,
    ResponseValidationError,
    ServerError,
    StateMismatchError,
    TokenUnavailableError,
    TransportError,
)
from arcticlink.features import (
    ActivityFeature,
    CalendarFeature,
    NightlyRechargeFeature,
    PpiFeature,
    SleepFeature,
    TrainingSessionFeature,
    UserTestFeature,
)
from arcticlink.oauth import (
    Scope,
    Token,
    build_authorization_url,
    generate_state,
    parse_authorization_response,
)

__all__ = [
    "APIError",
    "AccessLinkClient",
    "AccessLinkError",
    "ActivityFeature",
    "AsyncAccessLinkClient",
    "AsyncInMemoryTokenStore",
    "AsyncOAuthClient",
    "AsyncStaticToken",
    "AsyncTokenManager",
    "AsyncTokenProvider",
    "AsyncTokenStore",
    "AuthenticationError",
    "BadRequestError",
    "CalendarFeature",
    "InMemoryTokenStore",
    "InvalidRequestError",
    "NightlyRechargeFeature",
    "NotFoundError",
    "OAuthClient",
    "OAuthError",
    "PermissionDeniedError",
    "PpiFeature",
    "RateLimitError",
    "RequestTimeoutError",
    "ResponseValidationError",
    "RetryPolicy",
    "Scope",
    "ServerError",
    "SleepFeature",
    "StateMismatchError",
    "StaticToken",
    "Token",
    "TokenManager",
    "TokenProvider",
    "TokenStore",
    "TokenUnavailableError",
    "TrainingSessionFeature",
    "TransportError",
    "UserTestFeature",
    "__version__",
    "build_authorization_url",
    "generate_state",
    "models",
    "parse_authorization_response",
]
