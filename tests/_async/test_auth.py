import datetime as dt
import logging
from typing import Any
from urllib.parse import parse_qs, urlsplit

import anyio
import httpx
import pytest
import respx

from arcticlink import (
    AsyncAccessLinkClient,
    AsyncInMemoryTokenStore,
    AsyncOAuthClient,
    AsyncTokenManager,
    InvalidRequestError,
    OAuthError,
    RequestTimeoutError,
    ResponseValidationError,
    Scope,
    Token,
    TokenUnavailableError,
)
from arcticlink.oauth import TOKEN_URL

pytestmark = pytest.mark.anyio
RESPONSE: dict[str, Any] = {
    "access_token": "access-2",
    "token_type": "bearer",
    "refresh_token": "refresh-2",
    "expires_in": 43199,
    "scope": "sports:read",
    "jti": "00000000-0000-4000-8000-000000000000",
}


def make_token(expires_in: float | None = 3600, *, refresh: str | None = "refresh-1") -> Token:
    expires_at = None
    if expires_in is not None:
        expires_at = dt.datetime.now(dt.UTC) + dt.timedelta(seconds=expires_in)
    return Token(access_token="access-1", refresh_token=refresh, expires_at=expires_at)


def form(request: httpx.Request) -> dict[str, str]:
    return {key: values[0] for key, values in parse_qs(request.content.decode()).items()}


async def test_authorization_url() -> None:
    async with AsyncOAuthClient("id", "secret", redirect_uri="https://app.test/cb") as oauth:
        url = oauth.authorization_url([Scope.SPORTS_READ, Scope.SLEEP_READ], state="state")
    assert "secret" not in url
    assert parse_qs(urlsplit(url).query) == {
        "client_id": ["id"],
        "response_type": ["code"],
        "scope": ["sports:read sleep:read"],
        "state": ["state"],
        "redirect_uri": ["https://app.test/cb"],
    }


async def test_exchange_code(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.post(TOKEN_URL).respond(json=RESPONSE)
    async with AsyncOAuthClient("12345", "verySecret", redirect_uri="https://app.test/cb") as oauth:
        token = await oauth.exchange_code("the-code")
    request = route.calls.last.request
    # Example from Polar's documentation.
    assert request.headers["Authorization"] == "Basic MTIzNDU6dmVyeVNlY3JldA=="
    assert request.headers["Content-Type"] == "application/x-www-form-urlencoded"
    assert form(request) == {
        "grant_type": "authorization_code",
        "code": "the-code",
        "redirect_uri": "https://app.test/cb",
    }
    assert token.access_token == "access-2"
    assert token.refresh_token == "refresh-2"
    assert token.scopes == {"sports:read"}
    assert token.expires_at is not None
    remaining = token.expires_at - dt.datetime.now(dt.UTC)
    assert dt.timedelta(hours=11, minutes=59) < remaining < dt.timedelta(hours=12)


async def test_exchange_code_without_redirect_uri(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.post(TOKEN_URL).respond(json=RESPONSE)
    async with AsyncOAuthClient("id", "secret") as oauth:
        await oauth.exchange_code("the-code")
    assert "redirect_uri" not in form(route.calls.last.request)


async def test_refresh(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.post(TOKEN_URL).respond(json=RESPONSE)
    async with AsyncOAuthClient("id", "secret") as oauth:
        token = await oauth.refresh(make_token())
    assert form(route.calls.last.request) == {
        "grant_type": "refresh_token",
        "refresh_token": "refresh-1",
    }
    assert token.refresh_token == "refresh-2"


async def test_refresh_keeps_old_refresh_token(respx_mock: respx.MockRouter) -> None:
    respx_mock.post(TOKEN_URL).respond(json={"access_token": "access-2"})
    async with AsyncOAuthClient("id", "secret") as oauth:
        token = await oauth.refresh(make_token())
    assert token.access_token == "access-2"
    assert token.refresh_token == "refresh-1"
    assert token.expires_at is None


async def test_invalid_arguments() -> None:
    with pytest.raises(InvalidRequestError):
        AsyncOAuthClient("", "secret")
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(InvalidRequestError):
            await oauth.exchange_code("")
        with pytest.raises(TokenUnavailableError):
            await oauth.refresh(make_token(refresh=None))


async def test_oauth_error(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.post(TOKEN_URL).respond(
        400, json={"error": "invalid_grant", "error_description": "Synthetic"}
    )
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(OAuthError, match="invalid_grant") as caught:
            await oauth.exchange_code("the-code")
    assert caught.value.error == "invalid_grant"
    assert caught.value.description == "Synthetic"
    assert caught.value.status_code == 400
    assert route.call_count == 1


async def test_unknown_oauth_error_is_not_part_of_the_message(
    respx_mock: respx.MockRouter,
) -> None:
    respx_mock.post(TOKEN_URL).respond(
        400, json={"error": "bad code the-code", "error_description": "the-code"}
    )
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(OAuthError, match="status 400") as caught:
            await oauth.exchange_code("the-code")
    assert caught.value.error == "bad code the-code"
    assert "the-code" not in str(caught.value)
    assert "the-code" not in repr(caught.value)


async def test_oauth_error_without_json(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.post(TOKEN_URL).respond(503, text="unavailable")
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(OAuthError) as caught:
            await oauth.exchange_code("the-code")
    assert caught.value.error is None
    assert route.call_count == 1


async def test_token_timeout_is_not_retried(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.post(TOKEN_URL).mock(side_effect=httpx.ReadTimeout("details"))
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(RequestTimeoutError):
            await oauth.exchange_code("the-code")
    assert route.call_count == 1


@pytest.mark.parametrize(
    "body",
    ["not json", "[]", '{"refresh_token": "leaked"}', '{"access_token": "", "x": "leaked"}'],
)
async def test_malformed_token_response(respx_mock: respx.MockRouter, body: str) -> None:
    respx_mock.post(TOKEN_URL).respond(200, text=body)
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(ResponseValidationError) as caught:
            await oauth.exchange_code("the-code")
    assert "leaked" not in str(caught.value)
    assert caught.value.payload is None


async def test_manager_uses_valid_token() -> None:
    async with AsyncOAuthClient("id", "secret") as oauth:
        for token in (make_token(), make_token(None)):
            manager = AsyncTokenManager(oauth, AsyncInMemoryTokenStore(token))
            assert await manager.get_access_token() == "access-1"


async def test_manager_with_empty_store() -> None:
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(TokenUnavailableError):
            await AsyncTokenManager(oauth, AsyncInMemoryTokenStore()).get_access_token()


@pytest.mark.parametrize("expires_in", [-1, 60])
async def test_manager_refreshes_expiring_token(
    respx_mock: respx.MockRouter, expires_in: float
) -> None:
    respx_mock.post(TOKEN_URL).respond(json=RESPONSE)
    store = AsyncInMemoryTokenStore(make_token(expires_in))
    async with AsyncOAuthClient("id", "secret") as oauth:
        assert await AsyncTokenManager(oauth, store).get_access_token() == "access-2"
    stored = await store.load()
    assert stored is not None
    assert stored.refresh_token == "refresh-2"


async def test_manager_without_refresh_token() -> None:
    async with AsyncOAuthClient("id", "secret") as oauth:
        store = AsyncInMemoryTokenStore(make_token(60, refresh=None))
        manager = AsyncTokenManager(oauth, store)
        assert await manager.get_access_token() == "access-1"
        assert await manager.refresh_access_token("access-1") is None
        await store.save(make_token(-1, refresh=None))
        with pytest.raises(TokenUnavailableError):
            await manager.get_access_token()


async def test_manager_reports_revoked_grant(respx_mock: respx.MockRouter) -> None:
    respx_mock.post(TOKEN_URL).respond(400, json={"error": "invalid_grant"})
    async with AsyncOAuthClient("id", "secret") as oauth:
        manager = AsyncTokenManager(oauth, AsyncInMemoryTokenStore(make_token(-1)))
        with pytest.raises(TokenUnavailableError):
            await manager.get_access_token()


async def test_manager_passes_on_other_oauth_errors(respx_mock: respx.MockRouter) -> None:
    respx_mock.post(TOKEN_URL).respond(401, json={"error": "invalid_client"})
    async with AsyncOAuthClient("id", "secret") as oauth:
        manager = AsyncTokenManager(oauth, AsyncInMemoryTokenStore(make_token(-1)))
        with pytest.raises(OAuthError, match="invalid_client"):
            await manager.get_access_token()


async def test_concurrent_requests_refresh_once(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.post(TOKEN_URL).respond(json=RESPONSE)
    results: list[str] = []
    async with AsyncOAuthClient("id", "secret") as oauth:
        manager = AsyncTokenManager(oauth, AsyncInMemoryTokenStore(make_token(-1)))

        async def worker() -> None:
            results.append(await manager.get_access_token())

        async with anyio.create_task_group() as group:
            for _ in range(5):
                group.start_soon(worker)
    assert results == ["access-2"] * 5
    assert route.call_count == 1


async def test_client_recovers_from_rejected_token(respx_mock: respx.MockRouter) -> None:
    respx_mock.post(TOKEN_URL).respond(json=RESPONSE)
    respx_mock.get(path="/v4/data/sports/list").mock(
        side_effect=[httpx.Response(401), httpx.Response(200, json={"sports": []})]
    )
    async with AsyncOAuthClient("id", "secret") as oauth:
        manager = AsyncTokenManager(oauth, AsyncInMemoryTokenStore(make_token()))
        async with AsyncAccessLinkClient(manager) as client:
            assert await client.sports.list() == []
        # Another task already refreshed the token, so no second refresh is needed.
        assert await manager.refresh_access_token("access-1") == "access-2"
    assert respx_mock.calls.call_count == 3


async def test_no_secrets_in_logs(
    respx_mock: respx.MockRouter, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    respx_mock.post(TOKEN_URL).respond(json=RESPONSE)
    async with AsyncOAuthClient("id", "client-secret") as oauth:
        await oauth.refresh(make_token())
    for secret in ("client-secret", "refresh-1", "refresh-2", "access-2"):
        assert secret not in caplog.text
