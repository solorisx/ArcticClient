"""Definitions of all documented v4 operations."""

from dataclasses import dataclass
from typing import Final, cast

from arcticlink import models as m
from arcticlink._ranges import RangeLimit
from arcticlink.oauth import Scope

BASE_URL: Final = "https://www.polaraccesslink.com/v4/data"


@dataclass(frozen=True, slots=True)
class Operation[ModelT: m.ResponseModel | None]:
    """A ``GET`` operation.

    ``response_model`` is ``NoneType`` for operations that do not return JSON.
    """

    path: str
    response_model: type[ModelT]
    scope: Scope | None
    range_limit: RangeLimit | None = None


TRAINING_SESSIONS = Operation(
    "/training-sessions/list",
    m.TrainingSessionListResponse,
    Scope.TRAINING_SESSIONS_READ,
    RangeLimit(90, days_with_features=1, timestamps=True),
)
TRAINING_TARGETS = Operation(
    "/training-target/calendar-targets", m.TrainingTargetsResponse, Scope.TRAINING_TARGETS_READ
)
FAVORITE_TARGETS = Operation(
    "/training-target/favorites", m.FavoriteTargetsResponse, Scope.TRAINING_TARGETS_READ
)
ACTIVITY = Operation(
    "/activity/list",
    m.ActivityListResponse,
    Scope.ACTIVITY_READ,
    RangeLimit(90, days_with_features=1, end_inclusive=True),
)
CALENDAR = Operation(
    "/calendar/list", m.CalendarResponse, Scope.CALENDAR_READ, RangeLimit(30, timestamps=True)
)
USER_TESTS = Operation(
    "/tests/list", m.UserTestsResponse, Scope.TESTS_READ, RangeLimit(90, days_with_features=1)
)
SLEEPS = Operation(
    "/sleeps", m.SleepsResponse, Scope.SLEEP_READ, RangeLimit(30, days_with_features=1)
)
SLEEP_WAKE_VECTORS = Operation(
    "/sleep-wake-vectors", m.SleepWakeVectorsResponse, Scope.SLEEP_READ, RangeLimit(7)
)
NIGHTLY_RECHARGE = Operation(
    "/nightly-recharge-results",
    m.NightlyRechargeResponse,
    Scope.NIGHTLY_RECHARGE_READ,
    RangeLimit(28, days_with_features=1),
)
CONTINUOUS_SAMPLES = Operation(
    "/continuous-samples",
    m.ContinuousSamplesResponse,
    Scope.CONTINUOUS_SAMPLES_READ,
    RangeLimit(30, end_inclusive=True),
)
PPI_SAMPLES = Operation(
    "/ppi-samples", m.PpiSamplesResponse, Scope.PPI_DATA_READ, RangeLimit(90, days_with_features=1)
)
SKIN_CONTACTS = Operation(
    "/skin-contacts", m.SkinContactResponse, Scope.SKIN_CONTACT_READ, RangeLimit(90)
)
TEMPERATURE_MEASUREMENTS = Operation(
    "/temperature-measurements",
    m.TemperatureMeasurementsResponse,
    Scope.TEMPERATURE_MEASUREMENT_READ,
    RangeLimit(90),
)
ACCOUNT_DATA = Operation("/user/account-data", m.AccountDataResponse, Scope.PROFILE_READ)
PROFILE_PICTURE = Operation("/user/profile-picture", type(None), Scope.PROFILE_READ)
USER_DEVICES = Operation("/user-devices", m.UserDevices, Scope.DEVICES_READ)
SPORTS = Operation("/sports/list", m.SportsResponse, Scope.SPORTS_READ)
SPORT_PROFILES = Operation("/sports/profiles", m.SportProfilesResponse, Scope.SPORTS_READ)
SPORT_PROFILE_CATALOG = Operation(
    "/sports/profile-list-catalog", m.SportProfileCatalogResponse, Scope.SPORTS_READ
)
ROUTE = Operation("/routes/{routeId}", m.RouteResponse, Scope.ROUTES_READ)
SUBSCRIPTIONS = Operation("/subscriptions", m.SubscriptionsResponse, Scope.USER_SUBSCRIPTION_READ)
ERROR_LOGS = Operation("/error-logs", m.ErrorLogsPage, Scope.TELEMETRY_READ)
MOBILE_TELEMETRY = Operation(
    "/mobile-telemetry-entries", m.MobileTelemetryPage, Scope.TELEMETRY_READ
)
TELEMETRY_LOGS = Operation("/telemetry-logs", m.TelemetryLogsPage, Scope.TELEMETRY_READ)
HELLO = Operation("/hello", type(None), None)

ALL_OPERATIONS: Final[tuple[Operation[m.ResponseModel | None], ...]] = tuple(
    cast("Operation[m.ResponseModel | None]", value)
    for value in list(globals().values())
    if isinstance(value, Operation)
)
