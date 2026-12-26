"""Cancellation while a refreshed token is saved. Only the asynchronous client can be cancelled."""

import asyncio
import datetime as dt

import anyio
import anyio.lowlevel
import pytest
import respx

from arcticlink import AsyncOAuthClient, AsyncTokenManager, Token
from arcticlink._cancellation import SAVE_ATTEMPTS
from arcticlink.oauth import TOKEN_URL

pytestmark = pytest.mark.anyio


class SlowStore:
    """Store whose ``save`` takes a while, and optionally fails afterwards."""

    def __init__(self, delay: float = 0.05, error: Exception | None = None) -> None:
        expired = dt.datetime.now(dt.UTC) - dt.timedelta(hours=1)
        self.token = Token(access_token="access-1", refresh_token="refresh-1", expires_at=expired)
        self.delay = delay
        self.error = error
        self.saving = anyio.Event()

    async def load(self) -> Token | None:
        return self.token

    async def save(self, token: Token) -> None:
        self.saving.set()
        await anyio.sleep(self.delay)
        if self.error is not None:
            raise self.error
        self.token = token


@pytest.fixture
def token_route(respx_mock: respx.MockRouter) -> respx.Route:
    return respx_mock.post(TOKEN_URL).respond(
        json={"access_token": "access-2", "refresh_token": "refresh-2", "expires_in": 3600}
    )


async def test_cancelled_scope_saves_the_token(token_route: respx.Route) -> None:
    store = SlowStore()
    returned: list[str] = []
    async with AsyncOAuthClient("id", "secret") as oauth:
        manager = AsyncTokenManager(oauth, store)

        async def cancelled() -> None:
            returned.append(await manager.get_access_token())

        async def waiting() -> None:
            # The lock is held until the token is saved, so this must not refresh again.
            assert await manager.get_access_token() == "access-2"

        async with anyio.create_task_group() as outer:
            async with anyio.create_task_group() as inner:
                inner.start_soon(cancelled)
                await store.saving.wait()
                outer.start_soon(waiting)
                await anyio.lowlevel.checkpoint()
                inner.cancel_scope.cancel()
            assert store.token.refresh_token == "refresh-2"
    assert returned == []
    assert token_route.call_count == 1


@pytest.mark.parametrize("anyio_backend", ["asyncio"])
@pytest.mark.parametrize("cancellations", [1, 2])
async def test_cancelled_asyncio_task_saves_the_token(
    token_route: respx.Route, cancellations: int
) -> None:
    # Cancel scopes do not protect from the cancellation of a task by asyncio itself.
    store = SlowStore()
    async with AsyncOAuthClient("id", "secret") as oauth:
        task = asyncio.create_task(AsyncTokenManager(oauth, store).get_access_token())
        await store.saving.wait()
        for _ in range(cancellations):
            task.cancel()
            await asyncio.sleep(0.01)
        with pytest.raises(asyncio.CancelledError):
            await task
    assert store.token.refresh_token == "refresh-2"
    assert token_route.call_count == 1


@pytest.mark.parametrize("anyio_backend", ["asyncio"])
async def test_asyncio_timeout_saves_the_token(token_route: respx.Route) -> None:
    store = SlowStore(delay=0.2)
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(TimeoutError):
            async with asyncio.timeout(0.1):
                await AsyncTokenManager(oauth, store).get_access_token()
    assert store.token.refresh_token == "refresh-2"
    assert token_route.call_count == 1


async def test_failed_save_is_reported_despite_cancellation(token_route: respx.Route) -> None:
    store = SlowStore(error=OSError("disk full"))
    failures: list[OSError] = []
    async with AsyncOAuthClient("id", "secret") as oauth:

        async def refresh() -> None:
            try:
                await AsyncTokenManager(oauth, store).get_access_token()
            except OSError as exc:
                failures.append(exc)

        async with anyio.create_task_group() as group:
            group.start_soon(refresh)
            await store.saving.wait()
            group.cancel_scope.cancel()
    assert [str(failure) for failure in failures] == ["disk full"]
    assert token_route.call_count == 1


async def test_save_has_a_time_limit(
    token_route: respx.Route, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("arcticlink._cancellation.SAVE_TIMEOUT", 0.05)
    store = SlowStore(delay=60)
    async with AsyncOAuthClient("id", "secret") as oauth:
        manager = AsyncTokenManager(oauth, store)
        with anyio.fail_after(5), pytest.raises(TimeoutError, match="token store"):
            await manager.refresh_access_token("access-1")
    assert token_route.call_count == 1


class CancelledStore(SlowStore):
    """Store whose backend is cancelled, although the task that uses it is not."""

    attempts = 0

    async def save(self, token: Token) -> None:
        self.attempts += 1
        if self.attempts > 5000:
            pytest.fail("saving is repeated without a limit")
        future: asyncio.Future[None] = asyncio.get_running_loop().create_future()
        future.cancel()
        await future


@pytest.mark.parametrize("anyio_backend", ["asyncio"])
async def test_cancelled_store_is_not_retried_forever(token_route: respx.Route) -> None:
    store = CancelledStore()
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(RuntimeError, match="token store") as caught:
            await AsyncTokenManager(oauth, store).get_access_token()
    assert store.attempts == SAVE_ATTEMPTS
    assert isinstance(caught.value.__cause__, asyncio.CancelledError)
    assert token_route.call_count == 1


@pytest.mark.parametrize("anyio_backend", ["asyncio"])
async def test_time_limit_applies_between_attempts(
    token_route: respx.Route, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Without a limit on attempts, only a loop that yields control can reach the time limit.
    monkeypatch.setattr("arcticlink._cancellation.SAVE_ATTEMPTS", 1_000_000)
    monkeypatch.setattr("arcticlink._cancellation.SAVE_TIMEOUT", 0.001)
    store = CancelledStore()
    async with AsyncOAuthClient("id", "secret") as oauth:
        with pytest.raises(TimeoutError, match="token store"):
            await AsyncTokenManager(oauth, store).get_access_token()
    assert token_route.call_count == 1
