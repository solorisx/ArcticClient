"""Request and response handling shared by the asynchronous and synchronous clients."""

import datetime as dt
import random
from collections.abc import Mapping
from dataclasses import dataclass, field
from email.utils import parsedate_to_datetime
from importlib.metadata import version
from typing import Final, cast

import httpx
from pydantic import ValidationError

from arcticlink import errors
from arcticlink.models import ResponseModel

__version__: Final = version("arcticlink")
DEFAULT_TIMEOUT: Final = httpx.Timeout(30.0, connect=10.0)
_MAX_API_MESSAGE_LENGTH: Final = 500

type QueryParams = Mapping[str, str | list[str]]


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """When and how failed requests are repeated.

    Only data requests are retried. They are all ``GET`` requests and thus safe to repeat. The
    delay grows exponentially with full jitter, unless the API sends ``Retry-After``.

    A rate-limited request (429) is only retried if the API sends ``Retry-After``, because
    rejected requests still count towards the 24-hour quota.

    Attributes:
        max_retries: Retries after the first attempt. ``0`` disables retrying.
        backoff_base: Upper bound of the first delay, in seconds.
        backoff_max: Upper bound of any backoff delay, in seconds.
        max_retry_after: Longest ``Retry-After`` to wait for, in seconds. If the API asks for
            more, the error is raised immediately.
        retry_statuses: Status codes other than 429 that are retried.

    """

    max_retries: int = 2
    backoff_base: float = 0.5
    backoff_max: float = 8.0
    max_retry_after: float = 60.0
    retry_statuses: frozenset[int] = field(default=frozenset({500, 502, 503, 504}))

    def __post_init__(self) -> None:
        if min(self.max_retries, self.backoff_base, self.backoff_max, self.max_retry_after) < 0:
            raise errors.InvalidRequestError("retry settings must not be negative")

    def delay(self, attempt: int, response: httpx.Response | None) -> float | None:
        """Return the seconds to wait before the next attempt, or ``None`` to give up.

        Args:
            attempt: Number of retries already made.
            response: The error response, or ``None`` after a transport failure.

        """
        if attempt >= self.max_retries:
            return None
        if response is not None:
            retryable = response.status_code == 429 or response.status_code in self.retry_statuses
            if not retryable:
                return None
            retry_after = parse_retry_after(response)
            if retry_after is not None:
                seconds = retry_after.total_seconds()
                return seconds if seconds <= self.max_retry_after else None
            if response.status_code == 429:
                return None
        ceiling = min(self.backoff_max, self.backoff_base * 2 ** min(attempt, 32))
        return random.uniform(0, ceiling)  # noqa: S311


def parse_retry_after(response: httpx.Response) -> dt.timedelta | None:
    """Parse ``Retry-After``, given either in seconds or as an HTTP date."""
    value = response.headers.get("Retry-After", "").strip()
    try:
        if value.isascii() and value.isdigit():
            return dt.timedelta(seconds=int(value))
        date = parsedate_to_datetime(value)
    except (ValueError, OverflowError):
        return None
    if date.tzinfo is None:
        date = date.replace(tzinfo=dt.UTC)
    return max(date - dt.datetime.now(dt.UTC), dt.timedelta(0))


def user_agent(application: str | None) -> str:
    """Return the ``User-Agent``, starting with the application's own identification."""
    sdk = f"arcticlink/{__version__}"
    return f"{application} {sdk}" if application else sdk


def decode_json(response: httpx.Response) -> object:
    """Decode JSON.

    Raises:
        ValueError: If the body is not valid JSON.

    """
    return cast("object", response.json())


def string_field(payload: object, key: str) -> str | None:
    """Return a non-empty string from a JSON object, truncated to a sensible length."""
    if not isinstance(payload, dict):
        return None
    value = cast("dict[str, object]", payload).get(key)
    return value[:_MAX_API_MESSAGE_LENGTH] if isinstance(value, str) and value else None


def parse_model[ModelT: ResponseModel](
    response: httpx.Response, model: type[ModelT], path: str
) -> ModelT:
    """Parse a successful response into ``model``."""
    try:
        payload = decode_json(response)
    except ValueError:
        raise errors.ResponseValidationError(
            f"GET {path} did not return valid JSON", payload=response.text
        ) from None
    try:
        return model.model_validate(payload)
    except ValidationError as exc:
        raise errors.ResponseValidationError(
            f"GET {path} returned an unexpected structure: {exc}", payload=payload
        ) from exc


def api_error(response: httpx.Response, path: str) -> errors.APIError:
    """Create the exception that describes an unsuccessful response."""
    status = response.status_code
    try:
        payload = decode_json(response)
        api_message = string_field(payload, "errorMessage") or string_field(payload, "error")
    except ValueError:
        api_message = None
    message = f"GET {path} failed with status {status}"
    if api_message:
        message = f"{message}: {api_message}"
    if status == 429:
        return errors.RateLimitError(
            message,
            status_code=status,
            path=path,
            api_message=api_message,
            retry_after=parse_retry_after(response),
        )
    by_status: dict[int, type[errors.APIError]] = {
        400: errors.BadRequestError,
        401: errors.AuthenticationError,
        403: errors.PermissionDeniedError,
        404: errors.NotFoundError,
    }
    error_type = by_status.get(status, errors.ServerError if status >= 500 else errors.APIError)
    return error_type(message, status_code=status, path=path, api_message=api_message)


def transport_error(exc: httpx.RequestError, target: str) -> errors.TransportError:
    """Convert an httpx exception."""
    if isinstance(exc, httpx.TimeoutException):
        return errors.RequestTimeoutError(f"{target} timed out ({type(exc).__name__})")
    return errors.TransportError(f"{target} failed ({type(exc).__name__})")


def oauth_error(response: httpx.Response) -> errors.OAuthError:
    """Create the exception that describes an error of the token endpoint."""
    try:
        payload = decode_json(response)
    except ValueError:
        payload = None
    error = string_field(payload, "error")
    description = string_field(payload, "error_description")
    status = response.status_code
    message = f"The token endpoint answered with status {status}"
    if error:
        message = f"{message}: {error}"
    return errors.OAuthError(message, error=error, description=description, status_code=status)
