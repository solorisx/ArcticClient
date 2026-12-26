"""Check that an installed package works. Runs without the repository's dependencies."""

import datetime as dt
from importlib.metadata import version
from importlib.resources import files

import httpx

import arcticlink as sdk


def handler(request: httpx.Request) -> httpx.Response:
    """Answer like the API."""
    assert request.headers["Authorization"] == "Bearer token"
    return httpx.Response(200, json={"trainingSessions": []})


assert "site-packages" in str(sdk.__file__)
assert sdk.__version__ == version("arcticlink")
assert files("arcticlink").joinpath("py.typed").is_file()
with (
    httpx.Client(transport=httpx.MockTransport(handler)) as http_client,
    sdk.AccessLinkClient("token", http_client=http_client) as client,
):
    assert client.training_sessions.list(dt.date(2026, 1, 1), dt.date(2026, 6, 1)) == []
print(f"arcticlink {sdk.__version__} works")
