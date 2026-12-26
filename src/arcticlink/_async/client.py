"""Entry point of the SDK."""

from types import TracebackType
from typing import Self

import httpx

from arcticlink import _http
from arcticlink import _operations as ops
from arcticlink._async import resources
from arcticlink._async.auth import AsyncStaticToken, AsyncTokenProvider
from arcticlink._async.session import AsyncSession
from arcticlink._http import RetryPolicy


class AsyncAccessLinkClient:
    """Client for the data of one user.

    Use it as a context manager, or call ``aclose`` when done.

    Args:
        auth: An access token, or a token provider such as ``AsyncTokenManager``.
        http_client: HTTP client to use, for example to share a connection pool between users
            or to configure a proxy or transport. It is not closed by this object.
        timeout: Timeout in seconds or as ``httpx.Timeout``. Defaults to 30 seconds (10 seconds
            to connect), or to the timeout of ``http_client`` if one is passed.
        retry: Retry behaviour.
        user_agent: Name and version of your application, such as ``"MyApp/1.0"``. Polar's API
            agreement requires applications to identify themselves.
        base_url: Base URL of the API. Access tokens are sent to it, so only change it for tests.

    Attributes:
        training_sessions: Training sessions, samples and recorded GPS routes.
        training_targets: Planned training sessions and favourites.
        activity: Daily activity.
        calendar: Calendar entries.
        tests: Test results.
        sleep: Sleep results.
        nightly_recharge: Overnight recovery.
        continuous_samples: Continuous heart rate.
        ppi: Pulse-to-pulse intervals.
        skin_contact: Skin contact periods.
        temperature: Temperature measurements.
        routes: Planned routes.
        sports: Sports catalogue and sport profiles.
        account: Account data and physical information.
        devices: Devices.
        subscriptions: Paid subscriptions.
        telemetry: Technical logs.

    """

    def __init__(
        self,
        auth: str | AsyncTokenProvider,
        *,
        http_client: httpx.AsyncClient | None = None,
        timeout: float | httpx.Timeout | None = None,
        retry: RetryPolicy | None = None,
        user_agent: str | None = None,
        base_url: str = ops.BASE_URL,
    ) -> None:
        self._owns_http_client = http_client is None
        self._http_client = http_client or httpx.AsyncClient(timeout=_http.DEFAULT_TIMEOUT)
        self._session = AsyncSession(
            self._http_client,
            AsyncStaticToken(auth) if isinstance(auth, str) else auth,
            base_url=base_url,
            retry=retry or RetryPolicy(),
            timeout=None if timeout is None else httpx.Timeout(timeout),
            user_agent=_http.user_agent(user_agent),
        )
        self.training_sessions = resources.AsyncTrainingSessions(self._session)
        self.training_targets = resources.AsyncTrainingTargets(self._session)
        self.activity = resources.AsyncActivity(self._session)
        self.calendar = resources.AsyncCalendar(self._session)
        self.tests = resources.AsyncUserTests(self._session)
        self.sleep = resources.AsyncSleep(self._session)
        self.nightly_recharge = resources.AsyncNightlyRecharge(self._session)
        self.continuous_samples = resources.AsyncContinuousSamples(self._session)
        self.ppi = resources.AsyncPpi(self._session)
        self.skin_contact = resources.AsyncSkinContact(self._session)
        self.temperature = resources.AsyncTemperature(self._session)
        self.routes = resources.AsyncRoutes(self._session)
        self.sports = resources.AsyncSports(self._session)
        self.account = resources.AsyncAccount(self._session)
        self.devices = resources.AsyncDevices(self._session)
        self.subscriptions = resources.AsyncSubscriptions(self._session)
        self.telemetry = resources.AsyncTelemetry(self._session)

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

    async def hello(self) -> str:
        """Return the greeting of the API. Needs no token, so it only checks connectivity."""
        return (await self._session.get_raw(ops.HELLO, accept="text/plain")).text
