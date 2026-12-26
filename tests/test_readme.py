"""Run the examples of the README against a mocked API."""

import datetime as dt
import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
import respx

import arcticlink
from arcticlink import AccessLinkClient, Scope, Token, errors
from arcticlink._operations import BASE_URL
from arcticlink.oauth import TOKEN_URL

README = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
FIXTURES = Path(__file__).parent / "fixtures"
RESPONSES = {
    "/training-sessions/list": "training_sessions",
    "/training-target/favorites": "favorite_targets",
    "/routes/701": "route",
    "/sports/list": "sports",
    "/user/account-data": "account_data",
}


def examples() -> Iterator[Any]:
    for number, match in enumerate(re.finditer(r"^```python\n(.*?)^```", README, re.M | re.S)):
        heading = re.findall(r"^##+ (.+)$", README[: match.start()], re.M)[-1]
        yield pytest.param(match[1], id=f"{number}-{heading}")


class Database:
    def __init__(self) -> None:
        self.rows: dict[str, str] = {}

    def read(self, key: str) -> str | None:
        return self.rows.get(key)

    def write(self, key: str, text: str) -> None:
        self.rows[key] = text


@pytest.fixture
def opened(monkeypatch: pytest.MonkeyPatch) -> list[httpx.Client | httpx.AsyncClient]:
    """Collect all HTTP clients."""
    clients: list[httpx.Client | httpx.AsyncClient] = []
    for cls in (httpx.Client, httpx.AsyncClient):

        def record(self: Any, *args: Any, _init: Any = cls.__init__, **kwargs: Any) -> None:  # noqa: ANN401
            clients.append(self)
            _init(self, *args, **kwargs)

        monkeypatch.setattr(cls, "__init__", record)
    return clients


@pytest.fixture
def placeholders(
    respx_mock: respx.MockRouter, monkeypatch: pytest.MonkeyPatch
) -> Iterator[dict[str, Any]]:
    """Names that the README expects the reader to provide. Everything else must be imported."""
    for path, name in RESPONSES.items():
        payload = json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))
        respx_mock.get(BASE_URL + path).respond(json=payload)
    respx_mock.post(TOKEN_URL).respond(json={"access_token": "synthetic", "expires_in": 3600})
    respx_mock._assert_all_called = False
    monkeypatch.setattr(arcticlink, "generate_state", lambda: "state")
    with AccessLinkClient("synthetic") as client:
        yield {
            "CLIENT_ID": "id",
            "CLIENT_SECRET": "secret",
            "REDIRECT_URI": "https://example.com/callback",
            "request_url": "https://example.com/callback?state=state&code=code",
            "token": Token(access_token="synthetic"),
            "client": client,
            "database": Database(),
            "save": lambda _: None,
            "start": dt.date(2026, 3, 2),
            "end": dt.date(2026, 3, 4),
            "day": dt.date(2026, 3, 2),
            "next_day": dt.date(2026, 3, 3),
        }


@pytest.mark.parametrize("code", list(examples()))
def test_example(
    code: str,
    placeholders: dict[str, Any],
    opened: list[httpx.Client | httpx.AsyncClient],
) -> None:
    opened.clear()
    namespace = dict(placeholders)
    exec(compile(code, "README.md", "exec"), namespace)  # noqa: S102
    assert all(client.is_closed for client in opened)

    if "url" in namespace:
        requested = parse_qs(urlsplit(namespace["url"]).query)["scope"][0].split()
        assert {Scope.PROFILE_READ, Scope.TRAINING_SESSIONS_READ} <= set(requested)
    if store_type := namespace.get("DatabaseTokenStore"):
        store = store_type("user")
        assert store.load() is None
        store.save(placeholders["token"])
        assert store.load() == placeholders["token"]


def test_exception_table() -> None:
    table = README.split("| Exception | Meaning |")[1].split("\n\n")[0]
    listed = set(re.findall(r"`(\w+Error)`", table))
    public = {
        name
        for name, value in vars(errors).items()
        if isinstance(value, type) and issubclass(value, errors.AccessLinkError)
    }
    assert public - listed == {"AccessLinkError", "APIError"}
    for name in ("OAuthError", "StateMismatchError", "TokenUnavailableError"):
        assert not issubclass(getattr(errors, name), errors.APIError)
    assert "those with a status code derive from `APIError`" not in README
