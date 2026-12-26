"""Exceptions raised by the SDK.

Every exception derives from :class:`AccessLinkError`. Messages never contain tokens, client
secrets or user data from responses, but they do include the error message sent by the API.
"""

import datetime as dt
from typing import Any


class AccessLinkError(Exception):
    """Base class of all SDK exceptions."""

    def __reduce__(self) -> tuple[Any, ...]:
        # Without this, exceptions with keyword arguments cannot leave a worker process.
        return _restore, (type(self), self.args, self.__dict__)


def _restore(
    error_type: type[AccessLinkError], args: tuple[Any, ...], attributes: dict[str, Any]
) -> AccessLinkError:
    error = error_type.__new__(error_type, *args)
    error.__dict__.update(attributes)
    return error


class InvalidRequestError(AccessLinkError, ValueError):
    """The arguments are invalid. Nothing was sent."""


class TransportError(AccessLinkError):
    """No usable response was received, for example because of a connection failure."""


class RequestTimeoutError(TransportError):
    """The request timed out."""


class ResponseValidationError(AccessLinkError):
    """A successful response did not have the documented structure.

    Attributes:
        payload: The decoded JSON, or the raw text if it was not JSON. It may contain personal
            data and is therefore not part of the message.

    """

    def __init__(self, message: str, *, payload: object = None) -> None:
        super().__init__(message)
        self.payload = payload


class APIError(AccessLinkError):
    """The API answered with an error status.

    Attributes:
        status_code: HTTP status code.
        path: Path of the operation.
        api_message: Message sent by the API, if any.

    """

    def __init__(
        self, message: str, *, status_code: int, path: str, api_message: str | None = None
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.path = path
        self.api_message = api_message


class BadRequestError(APIError):
    """The API rejected the request as invalid (400)."""


class AuthenticationError(APIError):
    """The access token is missing, invalid or expired (401)."""


class PermissionDeniedError(APIError):
    """The token lacks a scope, or the user has not given a mandatory consent (403)."""


class NotFoundError(APIError):
    """The resource does not exist (404)."""


class RateLimitError(APIError):
    """The client ID exceeded its request quota (429).

    Attributes:
        retry_after: How long the API asked to wait, if it said so.

    """

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        path: str,
        api_message: str | None = None,
        retry_after: dt.timedelta | None = None,
    ) -> None:
        super().__init__(message, status_code=status_code, path=path, api_message=api_message)
        self.retry_after = retry_after


class ServerError(APIError):
    """The API failed to process the request (5xx)."""


class OAuthError(AccessLinkError):
    """The authorisation server reported an error.

    Attributes:
        error: OAuth error code such as ``invalid_grant``, if one was sent.
        description: Human-readable description, if one was sent.
        status_code: HTTP status code, or ``None`` if the error came from a redirect.

    """

    def __init__(
        self,
        message: str,
        *,
        error: str | None = None,
        description: str | None = None,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.error = error
        self.description = description
        self.status_code = status_code


class StateMismatchError(AccessLinkError):
    """The ``state`` in a redirect is missing or wrong. Treat the redirect as forged."""


class TokenUnavailableError(AccessLinkError):
    """There is no usable token. The user has to authorise the application (again)."""
