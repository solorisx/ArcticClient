"""OAuth 2.0 primitives that do not perform any network access."""

import datetime as dt
import hmac
import secrets
from collections.abc import Iterable
from enum import StrEnum
from typing import Annotated, Final, Self
from urllib.parse import parse_qs, urlencode, urlsplit

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, ValidationError

from arcticlink._http import describe_oauth_error
from arcticlink.errors import (
    InvalidRequestError,
    OAuthError,
    ResponseValidationError,
    StateMismatchError,
)
from arcticlink.models._base import UtcDatetime

AUTHORIZE_URL: Final = "https://auth.polar.com/oauth/authorize"
TOKEN_URL: Final = "https://auth.polar.com/oauth/token"  # noqa: S105


class Scope(StrEnum):
    """OAuth scopes of the v4 API."""

    ACTIVITY_READ = "activity:read"
    CALENDAR_READ = "calendar:read"
    CONTINUOUS_SAMPLES_READ = "continuous_samples:read"
    DEVICES_READ = "devices:read"
    NIGHTLY_RECHARGE_READ = "nightly_recharge:read"
    PPI_DATA_READ = "ppi_data:read"
    PROFILE_READ = "profile:read"
    ROUTES_READ = "routes:read"
    SKIN_CONTACT_READ = "skin_contact:read"
    SLEEP_READ = "sleep:read"
    SPORTS_READ = "sports:read"
    TELEMETRY_READ = "telemetry:read"
    """Named by the telemetry operations but missing from Polar's list of scopes."""

    TEMPERATURE_MEASUREMENT_READ = "temperature_measurement:read"
    TESTS_READ = "tests:read"
    TRAINING_SESSIONS_READ = "training_sessions:read"
    TRAINING_TARGETS_READ = "training_targets:read"
    USER_SUBSCRIPTION_READ = "user_subscription:read"


def _require_bearer(value: str) -> str:
    if value.lower() != "bearer":
        raise ValueError("only bearer tokens are supported")
    return value


_TokenType = Annotated[str, AfterValidator(_require_bearer)]


class Token(BaseModel):
    """Access and refresh token of one user.

    The secrets are left out of ``repr``. Serialise with ``model_dump_json`` and restore with
    ``Token.model_validate_json`` to persist a token; store the result like a password.

    Only bearer tokens are supported. If ``expires_at`` has no time zone, it is assumed to be UTC.
    """

    model_config = ConfigDict(frozen=True, hide_input_in_errors=True)

    access_token: str = Field(repr=False, min_length=1)
    refresh_token: str | None = Field(default=None, repr=False)
    token_type: _TokenType = "bearer"  # noqa: S105
    expires_at: UtcDatetime | None = None
    scope: str | None = None

    @property
    def scopes(self) -> frozenset[str]:
        """Scopes granted by the user."""
        return frozenset((self.scope or "").split())

    def is_expired(self, *, leeway: dt.timedelta = dt.timedelta(0)) -> bool:
        """Whether the token has expired or will expire within ``leeway``.

        A token without a known expiry is treated as valid.
        """
        return self.expires_at is not None and dt.datetime.now(dt.UTC) + leeway >= self.expires_at

    @classmethod
    def from_response(cls, payload: object, *, previous: Self | None = None) -> Self:
        """Create a token from the JSON returned by the token endpoint.

        Args:
            payload: Decoded JSON.
            previous: Token that was refreshed. Its refresh token and scope are kept if the
                response does not contain new ones, as allowed by RFC 6749.

        Raises:
            ResponseValidationError: If the response is not a valid token response.

        """
        try:
            response = _TokenResponse.model_validate(payload)
        except ValidationError:
            # Neither chained nor carrying the payload, because both would expose tokens.
            raise ResponseValidationError("The token endpoint sent an invalid response") from None
        expires_at = None
        if response.expires_in is not None:
            expires_at = dt.datetime.now(dt.UTC) + dt.timedelta(seconds=response.expires_in)
        return cls(
            access_token=response.access_token,
            refresh_token=response.refresh_token or (previous.refresh_token if previous else None),
            token_type=response.token_type,
            expires_at=expires_at,
            scope=response.scope or (previous.scope if previous else None),
        )


class _TokenResponse(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    access_token: str = Field(min_length=1)
    refresh_token: str | None = None
    token_type: _TokenType = "bearer"  # noqa: S105
    expires_in: int | None = Field(default=None, ge=0, le=10 * 365 * 24 * 3600)
    scope: str | None = None


def generate_state() -> str:
    """Return an unguessable ``state`` value. Keep it in the user's session until the redirect."""
    return secrets.token_urlsafe(32)


def build_authorization_url(
    client_id: str, scopes: Iterable[str], *, state: str, redirect_uri: str | None = None
) -> str:
    """Return the URL to which the user has to be redirected to grant access."""
    if isinstance(scopes, str):
        raise InvalidRequestError("scopes must be a collection of scopes, not a string")
    scope = " ".join(dict.fromkeys(str(item) for item in scopes))
    if not scope:
        raise InvalidRequestError("at least one scope is required")
    if not state:
        raise InvalidRequestError("state must not be empty")
    query = {"client_id": client_id, "response_type": "code", "scope": scope, "state": state}
    if redirect_uri is not None:
        query["redirect_uri"] = redirect_uri
    return f"{AUTHORIZE_URL}?{urlencode(query)}"


def parse_authorization_response(url: str, *, expected_state: str) -> str:
    """Validate the redirect sent after authorisation and return the authorisation code.

    Args:
        url: Complete URL, or path and query, at which the redirect was received.
        expected_state: The ``state`` that was used to build the authorisation URL.

    Raises:
        StateMismatchError: If ``state`` is missing, repeated or different.
        OAuthError: If the user denied access or the request was invalid.
        InvalidRequestError: If the URL contains no authorisation code, or is ambiguous because it
            repeats a parameter or contains both a code and an error.

    """
    query = parse_qs(urlsplit(url).query, keep_blank_values=True)
    states = query.get("state", [])
    state = states[0] if len(states) == 1 else ""
    if not expected_state or not hmac.compare_digest(state.encode(), expected_state.encode()):
        raise StateMismatchError("The state of the authorisation response does not match")
    if any(len(query.get(name, [])) > 1 for name in ("code", "error", "error_description")):
        raise InvalidRequestError("The authorisation response contains a parameter more than once")
    error = query.get("error", [""])[0]
    code = query.get("code", [""])[0]
    if error and code:
        raise InvalidRequestError("The authorisation response contains both a code and an error")
    if error:
        raise OAuthError(
            describe_oauth_error("Authorisation failed", error),
            error=error,
            description=query.get("error_description", [""])[0] or None,
        )
    if not code:
        raise InvalidRequestError("The authorisation response contains no code")
    return code
