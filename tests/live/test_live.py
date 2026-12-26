"""Read-only checks against the real API.

They run only if ``POLAR_ACCESS_TOKEN`` is set, use the account that the token belongs to and
print no user data. Operations whose scope was not granted are skipped. Set ``POLAR_LIVE_DATE`` to a
day for which the account has data; the default is yesterday.
"""

import datetime as dt
import os
from collections.abc import Callable, Iterator
from typing import Any

import pytest

from arcticlink import (
    AccessLinkClient,
    ActivityFeature,
    CalendarFeature,
    NightlyRechargeFeature,
    NotFoundError,
    PermissionDeniedError,
    PpiFeature,
    SleepFeature,
    TrainingSessionFeature,
    UserTestFeature,
)

TOKEN = os.environ.get("POLAR_ACCESS_TOKEN", "")
pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(not TOKEN, reason="POLAR_ACCESS_TOKEN is not set"),
]
ONE_DAY = dt.timedelta(days=1)
DATE = (
    dt.date.fromisoformat(os.environ["POLAR_LIVE_DATE"])
    if "POLAR_LIVE_DATE" in os.environ
    else dt.datetime.now(dt.UTC).date() - ONE_DAY
)
WEEK = (DATE - 6 * ONE_DAY, DATE + ONE_DAY)
DAY = (DATE, DATE + ONE_DAY)


@pytest.fixture(scope="module")
def client() -> Iterator[AccessLinkClient]:
    with AccessLinkClient(TOKEN, user_agent="arcticlink-live-tests") as instance:
        yield instance


def test_hello(client: AccessLinkClient) -> None:
    assert client.hello()


@pytest.mark.parametrize(
    "call",
    [
        lambda c: c.training_sessions.list(*WEEK),
        lambda c: c.training_sessions.list(*WEEK, features=TrainingSessionFeature),
        lambda c: c.training_targets.list(*WEEK),
        lambda c: c.training_targets.favorites(),
        lambda c: c.activity.list(*WEEK),
        lambda c: c.activity.list(*DAY, features=ActivityFeature),
        lambda c: c.calendar.list(*WEEK, features=CalendarFeature),
        lambda c: c.tests.list(*WEEK),
        lambda c: c.tests.list(*DAY, features=UserTestFeature),
        lambda c: c.sleep.list(*WEEK),
        lambda c: c.sleep.list(*DAY, features=SleepFeature),
        lambda c: c.sleep.wake_vectors(*WEEK),
        lambda c: c.nightly_recharge.list(*WEEK),
        lambda c: c.nightly_recharge.list(*DAY, features=NightlyRechargeFeature),
        lambda c: c.continuous_samples.heart_rate(*DAY),
        lambda c: c.ppi.list(*DAY, features=PpiFeature),
        lambda c: c.skin_contact.list(*WEEK),
        lambda c: c.temperature.list(*WEEK),
        lambda c: c.account.get(),
        lambda c: c.account.profile_picture(),
        lambda c: c.devices.get(),
        lambda c: c.sports.list(),
        lambda c: c.sports.profiles(),
        lambda c: c.sports.profile_catalog(),
        lambda c: c.subscriptions.list(),
        lambda c: c.telemetry.error_logs(),
        lambda c: c.telemetry.mobile_entries(),
        lambda c: c.telemetry.logs(),
    ],
)
def test_responses_can_be_parsed(
    client: AccessLinkClient, call: Callable[[AccessLinkClient], Any]
) -> None:
    try:
        call(client)
    except PermissionDeniedError:
        pytest.skip("scope not granted")
    except NotFoundError:
        pytest.skip("the account has no such data")
