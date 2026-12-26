import datetime as dt
import logging
import traceback
from email.utils import format_datetime
from typing import Any

import httpx
import pytest
import respx
from pydantic import ValidationError

from arcticlink import (
    APIError,
    AsyncAccessLinkClient,
    AuthenticationError,
    BadRequestError,
    InvalidRequestError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    RequestTimeoutError,
    ResponseValidationError,
    RetryPolicy,
    ServerError,
    TransportError,
)

pytestmark = pytest.mark.anyio
FAST = RetryPolicy(max_retries=2, backoff_base=0, backoff_max=0)
SPORTS: dict[str, Any] = {"sports": []}


class Provider:
    def __init__(self, replacement: str | None) -> None:
        self.replacement = replacement
        self.rejected: list[str] = []

    async def get_access_token(self) -> str:
        return "old"

    async def refresh_access_token(self, rejected: str) -> str | None:
        self.rejected.append(rejected)
        return self.replacement


async def test_request_headers(api: respx.MockRouter) -> None:
    route = api.get("/sports/list").respond(json=SPORTS)
    async with AsyncAccessLinkClient("secret", user_agent="MyApp/1.0") as client:
        assert await client.sports.list() == []
    headers = route.calls.last.request.headers
    assert headers["Authorization"] == "Bearer secret"
    assert headers["Accept"] == "application/json"
    assert headers["User-Agent"].startswith("MyApp/1.0 arcticlink/")


async def test_hello_sends_no_token(api: respx.MockRouter) -> None:
    route = api.get("/hello").respond(text="Hello, world!")
    async with AsyncAccessLinkClient("secret") as client:
        assert await client.hello() == "Hello, world!"
    assert "Authorization" not in route.calls.last.request.headers


async def test_empty_token_is_rejected() -> None:
    with pytest.raises(InvalidRequestError):
        AsyncAccessLinkClient("")


async def test_injected_http_client_stays_open_and_keeps_its_timeout() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=SPORTS)

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(
        transport=transport, timeout=7, auth=("user", "password")
    ) as http_client:
        async with AsyncAccessLinkClient("secret", http_client=http_client) as client:
            await client.sports.list()
        async with AsyncAccessLinkClient("secret", http_client=http_client, timeout=3) as client:
            await client.sports.list()
        assert not http_client.is_closed
    assert [request.extensions["timeout"]["read"] for request in requests] == [7, 3]
    assert requests[0].headers["Authorization"] == "Bearer secret"


async def test_custom_base_url(respx_mock: respx.MockRouter) -> None:
    respx_mock.get("https://example.test/data/sports/list").respond(json=SPORTS)
    async with AsyncAccessLinkClient("secret", base_url="https://example.test/data/") as client:
        assert await client.sports.list() == []


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (302, APIError),
        (400, BadRequestError),
        (401, AuthenticationError),
        (403, PermissionDeniedError),
        (404, NotFoundError),
        (418, APIError),
        (429, RateLimitError),
        (500, ServerError),
        (501, ServerError),
    ],
)
async def test_error_statuses(api: respx.MockRouter, status: int, expected: type[APIError]) -> None:
    api.get("/sports/list").respond(status, json={"errorMessage": "Synthetic problem"})
    async with AsyncAccessLinkClient("secret", retry=FAST) as client:
        with pytest.raises(APIError) as caught:
            await client.sports.list()
    assert type(caught.value) is expected
    assert str(caught.value) == f"GET /sports/list failed with status {status}"
    assert caught.value.status_code == status
    assert caught.value.path == "/sports/list"
    assert caught.value.api_message == "Synthetic problem"


async def test_alternative_error_message(api: respx.MockRouter) -> None:
    api.get("/sports/list").respond(400, json={"error": "Synthetic problem"})
    async with AsyncAccessLinkClient("secret") as client:
        with pytest.raises(BadRequestError) as caught:
            await client.sports.list()
    assert caught.value.api_message == "Synthetic problem"


@pytest.mark.parametrize("body", ["", "<html>", "[]", '{"errorMessage": 1}'])
async def test_error_without_message(api: respx.MockRouter, body: str) -> None:
    api.get("/sports/list").respond(400, text=body)
    async with AsyncAccessLinkClient("secret") as client:
        with pytest.raises(BadRequestError) as caught:
            await client.sports.list()
    assert caught.value.api_message is None


@pytest.mark.parametrize("status", [500, 502, 503, 504])
async def test_server_errors_are_retried(api: respx.MockRouter, status: int) -> None:
    route = api.get("/sports/list").mock(
        side_effect=[httpx.Response(status), httpx.Response(200, json=SPORTS)]
    )
    async with AsyncAccessLinkClient("secret", retry=FAST) as client:
        assert await client.sports.list() == []
    assert route.call_count == 2


@pytest.mark.parametrize("status", [400, 403, 404, 501])
async def test_other_errors_are_not_retried(api: respx.MockRouter, status: int) -> None:
    route = api.get("/sports/list").respond(status)
    async with AsyncAccessLinkClient("secret", retry=FAST) as client:
        with pytest.raises(APIError):
            await client.sports.list()
    assert route.call_count == 1


async def test_retries_are_limited(api: respx.MockRouter) -> None:
    route = api.get("/sports/list").respond(503)
    async with AsyncAccessLinkClient("secret", retry=FAST) as client:
        with pytest.raises(ServerError):
            await client.sports.list()
    assert route.call_count == 3


@pytest.mark.parametrize(
    ("raised", "expected"),
    [
        (httpx.ReadTimeout, RequestTimeoutError),
        (httpx.ConnectTimeout, RequestTimeoutError),
        (httpx.ConnectError, TransportError),
        (httpx.RemoteProtocolError, TransportError),
        (httpx.DecodingError, TransportError),
    ],
)
async def test_transport_failures(
    api: respx.MockRouter, raised: type[httpx.RequestError], expected: type[TransportError]
) -> None:
    route = api.get("/sports/list").mock(side_effect=raised("details"))
    async with AsyncAccessLinkClient("secret", retry=FAST) as client:
        with pytest.raises(expected) as caught:
            await client.sports.list()
    assert type(caught.value) is expected
    assert isinstance(caught.value.__cause__, raised)
    assert route.call_count == 3


async def test_transport_failure_then_success(api: respx.MockRouter) -> None:
    api.get("/sports/list").mock(
        side_effect=[httpx.ReadTimeout("details"), httpx.Response(200, json=SPORTS)]
    )
    async with AsyncAccessLinkClient("secret", retry=FAST) as client:
        assert await client.sports.list() == []


async def test_rate_limit_without_retry_after_is_not_retried(api: respx.MockRouter) -> None:
    route = api.get("/sports/list").respond(429)
    async with AsyncAccessLinkClient("secret", retry=FAST) as client:
        with pytest.raises(RateLimitError) as caught:
            await client.sports.list()
    assert caught.value.retry_after is None
    assert route.call_count == 1


async def test_short_retry_after_is_respected(
    api: respx.MockRouter, monkeypatch: pytest.MonkeyPatch
) -> None:
    delays: list[float] = []

    async def sleep(delay: float) -> None:
        delays.append(delay)

    monkeypatch.setattr("anyio.sleep", sleep)
    api.get("/sports/list").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "13"}),
            httpx.Response(503, headers={"Retry-After": "7"}),
            httpx.Response(200, json=SPORTS),
        ]
    )
    async with AsyncAccessLinkClient("secret") as client:
        assert await client.sports.list() == []
    assert delays == [13, 7]


async def test_long_retry_after_is_raised(api: respx.MockRouter) -> None:
    route = api.get("/sports/list").respond(429, headers={"Retry-After": "900"})
    async with AsyncAccessLinkClient("secret") as client:
        with pytest.raises(RateLimitError) as caught:
            await client.sports.list()
    assert caught.value.retry_after == dt.timedelta(minutes=15)
    assert route.call_count == 1


async def test_retry_after_date(api: respx.MockRouter) -> None:
    date = format_datetime(dt.datetime.now(dt.UTC) + dt.timedelta(hours=1), usegmt=True)
    api.get("/sports/list").respond(429, headers={"Retry-After": date})
    async with AsyncAccessLinkClient("secret") as client:
        with pytest.raises(RateLimitError) as caught:
            await client.sports.list()
    assert caught.value.retry_after is not None
    assert dt.timedelta(minutes=59) < caught.value.retry_after <= dt.timedelta(hours=1)


async def test_rejected_token_is_refreshed_once(api: respx.MockRouter) -> None:
    route = api.get("/sports/list").mock(
        side_effect=[httpx.Response(401), httpx.Response(200, json=SPORTS)]
    )
    provider = Provider("new")
    async with AsyncAccessLinkClient(provider) as client:
        assert await client.sports.list() == []
    assert provider.rejected == ["old"]
    assert [call.request.headers["Authorization"] for call in route.calls] == [
        "Bearer old",
        "Bearer new",
    ]


@pytest.mark.parametrize(("replacement", "calls"), [("new", 2), ("old", 1), (None, 1)])
async def test_persistent_401(api: respx.MockRouter, replacement: str | None, calls: int) -> None:
    route = api.get("/sports/list").respond(401)
    provider = Provider(replacement)
    async with AsyncAccessLinkClient(provider) as client:
        with pytest.raises(AuthenticationError):
            await client.sports.list()
    assert route.call_count == calls
    assert len(provider.rejected) == 1


async def test_invalid_json(api: respx.MockRouter) -> None:
    api.get("/sports/list").respond(200, text="not json")
    async with AsyncAccessLinkClient("secret") as client:
        with pytest.raises(ResponseValidationError, match="valid JSON") as caught:
            await client.sports.list()
    assert caught.value.payload == "not json"


async def test_unexpected_structure_does_not_leak_data(api: respx.MockRouter) -> None:
    payload = {"accountData": {"basicInfo": {"firstName": "Private", "email": ["private@x"]}}}
    api.get("/user/account-data").respond(json=payload)
    async with AsyncAccessLinkClient("secret") as client:
        with pytest.raises(ResponseValidationError, match=r"accountData\.basicInfo") as caught:
            await client.account.get()
    assert caught.value.payload == payload
    assert "private" not in str(caught.value).lower()
    assert "private" not in str(caught.value.__cause__).lower()


async def test_api_message_is_only_an_attribute(api: respx.MockRouter) -> None:
    api.get("/sports/list").respond(400, json={"errorMessage": "private@example.test"})
    async with AsyncAccessLinkClient("secret") as client:
        with pytest.raises(BadRequestError) as caught:
            await client.sports.list()
    assert caught.value.api_message == "private@example.test"
    assert "private" not in repr(caught.value)
    assert "private" not in "".join(traceback.format_exception(caught.value))


async def test_unexpected_keys_are_not_part_of_the_message(api: respx.MockRouter) -> None:
    api.get("/sports/list").respond(json=[{"localizedNames": {"private": 3}}])
    async with AsyncAccessLinkClient("secret") as client:
        with pytest.raises(ResponseValidationError) as caught:
            await client.sports.list()
    assert "sports.0.localizedNames.*" in str(caught.value)
    assert isinstance(caught.value.__cause__, ValidationError)
    assert "private" not in "".join(traceback.format_exception(caught.value))


@pytest.mark.parametrize("token", ["secret-token\n", "secret-token\u00fc", "secret token", ""])
async def test_token_that_does_not_fit_into_a_header(api: respx.MockRouter, token: str) -> None:
    route = api.get("/sports/list").mock(
        side_effect=[httpx.Response(401), httpx.Response(200, json=SPORTS)]
    )
    async with AsyncAccessLinkClient(Provider(token)) as client:
        with pytest.raises(InvalidRequestError) as caught:
            await client.sports.list()
    assert route.call_count == 1
    assert "secret" not in "".join(traceback.format_exception(caught.value))


async def test_logs_contain_no_secrets(
    api: respx.MockRouter, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    api.get("/sports/list").mock(
        side_effect=[httpx.Response(503), httpx.Response(200, json=SPORTS)]
    )
    async with AsyncAccessLinkClient("secret-token", retry=FAST) as client:
        await client.sports.list()
    assert "Retrying GET /sports/list" in caplog.text
    assert "secret-token" not in caplog.text
