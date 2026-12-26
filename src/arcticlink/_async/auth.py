"""Token acquisition, refresh and persistence."""

import datetime as dt
from collections.abc import Iterable
from types import TracebackType
from typing import Protocol, Self

import anyio
import httpx

from arcticlink import _http
from arcticlink._cancellation import save_completely
from arcticlink.errors import (
    InvalidRequestError,
    OAuthError,
    ResponseValidationError,
    TokenUnavailableError,
)
from arcticlink.oauth import TOKEN_URL, Token, build_authorization_url


class AsyncTokenProvider(Protocol):
    """Supplies access tokens to the client. Implement it to integrate custom token handling."""

    async def get_access_token(self) -> str:
        """Return an access token that is expected to be valid."""
        ...

    async def refresh_access_token(self, rejected: str) -> str | None:
        """Return a replacement after the API rejected ``rejected``, or ``None`` if impossible."""
        ...


class AsyncTokenStore(Protocol):
    """Persists the token of a single user. Create one instance per user."""

    async def load(self) -> Token | None:
        """Return the stored token, or ``None`` if there is none."""
        ...

    async def save(self, token: Token) -> None:
        """Replace the stored token.

        The asynchronous token manager waits at most 30 seconds. It may repeat the call with the
        same token if its task is cancelled in the meantime.
        """
        ...


class AsyncInMemoryTokenStore:
    """Token store that forgets the token when the process ends."""

    def __init__(self, token: Token | None = None) -> None:
        self._token = token

    async def load(self) -> Token | None:
        """Return the stored token, or ``None`` if there is none."""
        return self._token

    async def save(self, token: Token) -> None:
        """Replace the stored token."""
        self._token = token


class AsyncStaticToken:
    """Token provider for an access token that is managed elsewhere and never refreshed."""

    def __init__(self, access_token: str) -> None:
        if not access_token:
            raise InvalidRequestError("access_token must not be empty")
        self._access_token = access_token

    async def get_access_token(self) -> str:
        """Return the access token."""
        return self._access_token

    async def refresh_access_token(self, rejected: str) -> str | None:
        """Return ``None``, because the token cannot be refreshed."""
        return None


class AsyncOAuthClient:
    """Client of Polar's OAuth 2.0 authorisation server.

    Requests are never retried: an authorisation code can only be used once, and repeating a
    refresh whose response was lost could invalidate the grant.

    Args:
        client_id: Client ID from https://admin.polaraccesslink.com.
        client_secret: Client secret from the same page.
        redirect_uri: Redirect URL registered for the client. Mandatory if several are
            registered. It is sent consistently with both steps of the flow.
        http_client: HTTP client to use. It is not closed by this object.
        user_agent: Name and version of your application, such as ``"MyApp/1.0"``.

    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        *,
        redirect_uri: str | None = None,
        http_client: httpx.AsyncClient | None = None,
        user_agent: str | None = None,
    ) -> None:
        if not client_id or not client_secret:
            raise InvalidRequestError("client_id and client_secret must not be empty")
        self._client_id = client_id
        self._basic_auth = httpx.BasicAuth(client_id, client_secret)
        self._redirect_uri = redirect_uri
        self._owns_http_client = http_client is None
        self._http_client = http_client or httpx.AsyncClient(timeout=_http.DEFAULT_TIMEOUT)
        self._headers = {
            "Accept": "application/json",
            "User-Agent": _http.user_agent(user_agent),
        }

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the HTTP client unless it was passed in."""
        if self._owns_http_client:
            await self._http_client.aclose()

    def authorization_url(self, scopes: Iterable[str], *, state: str) -> str:
        """Return the URL to which the user has to be redirected to grant access.

        Args:
            scopes: Requested scopes, see [`Scope`][arcticlink.oauth.Scope].
            state: Value from [`generate_state`][arcticlink.oauth.generate_state]. Remember it and
                pass it to
                [`parse_authorization_response`][arcticlink.oauth.parse_authorization_response].

        """
        return build_authorization_url(
            self._client_id, scopes, state=state, redirect_uri=self._redirect_uri
        )

    async def exchange_code(self, code: str) -> Token:
        """Exchange an authorisation code for a token.

        Raises:
            OAuthError: If the code is invalid, expired or already used.

        """
        if not code:
            raise InvalidRequestError("code must not be empty")
        data = {"grant_type": "authorization_code", "code": code}
        if self._redirect_uri is not None:
            data["redirect_uri"] = self._redirect_uri
        return await self._request_token(data, previous=None)

    async def refresh(self, token: Token) -> Token:
        """Obtain a new token. Persist the result, as the refresh token may have changed.

        Raises:
            TokenUnavailableError: If ``token`` has no refresh token.
            OAuthError: If the refresh token is no longer valid.

        """
        if not token.refresh_token:
            raise TokenUnavailableError("The token has no refresh token")
        data = {"grant_type": "refresh_token", "refresh_token": token.refresh_token}
        return await self._request_token(data, previous=token)

    async def _request_token(self, data: dict[str, str], *, previous: Token | None) -> Token:
        try:
            response = await self._http_client.post(
                TOKEN_URL,
                data=data,
                headers=self._headers,
                auth=self._basic_auth,
                follow_redirects=False,
            )
        except httpx.RequestError as exc:
            raise _http.transport_error(exc, "Token request") from exc
        if not response.is_success:
            raise _http.oauth_error(response)
        try:
            payload = _http.decode_json(response)
        except ValueError:
            raise ResponseValidationError("The token endpoint did not return JSON") from None
        return Token.from_response(payload, previous=previous)


class AsyncTokenManager:
    """Token provider that refreshes tokens and writes them back to a store.

    The store is consulted for every request, so a token refreshed by another process is picked
    up. Concurrent requests of one instance trigger a single refresh. Use one instance per user,
    and lock the store yourself if several processes may refresh the same token at once.

    Args:
        oauth: Client used to refresh the token.
        store: Store that holds the user's token.
        leeway: How long before its expiry a token is refreshed.

    """

    def __init__(
        self,
        oauth: AsyncOAuthClient,
        store: AsyncTokenStore,
        *,
        leeway: dt.timedelta = dt.timedelta(minutes=5),
    ) -> None:
        self._oauth = oauth
        self._store = store
        self._leeway = leeway
        self._lock = anyio.Lock()

    async def get_access_token(self) -> str:
        """Return a valid access token, refreshing it first if necessary.

        Raises:
            TokenUnavailableError: If the user has to authorise the application (again).

        """
        token = await self._load()
        if not token.is_expired(leeway=self._leeway):
            return token.access_token
        async with self._lock:
            token = await self._load()
            if token.is_expired(leeway=self._leeway):
                if not token.refresh_token and not token.is_expired():
                    return token.access_token
                token = await self._refresh(token)
            return token.access_token

    async def refresh_access_token(self, rejected: str) -> str | None:
        """Return a replacement for a rejected token, or ``None`` if it cannot be refreshed.

        Raises:
            TokenUnavailableError: If the refresh token is no longer valid.

        """
        async with self._lock:
            token = await self._load()
            if token.access_token != rejected:
                return token.access_token
            if not token.refresh_token:
                return None
            return (await self._refresh(token)).access_token

    async def _load(self) -> Token:
        token = await self._store.load()
        if token is None:
            raise TokenUnavailableError("The token store is empty")
        return token

    async def _refresh(self, token: Token) -> Token:
        try:
            refreshed = await self._oauth.refresh(token)
        except OAuthError as exc:
            if exc.error == "invalid_grant":
                raise TokenUnavailableError("The refresh token is no longer valid") from exc
            raise
        await save_completely(self._store.save, refreshed)
        return refreshed
