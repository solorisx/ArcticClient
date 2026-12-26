"""Resource groups of the API."""

import builtins
import datetime as dt
from collections.abc import AsyncGenerator, Iterable
from enum import StrEnum

from arcticlink import _operations as ops
from arcticlink import features as f
from arcticlink import models as m
from arcticlink._async.session import AsyncSession
from arcticlink._ranges import window_params
from arcticlink.errors import InvalidRequestError, ResponseValidationError


def _check_features[FeatureT: StrEnum](
    kind: type[FeatureT], features: Iterable[FeatureT]
) -> list[FeatureT]:
    try:
        return list(dict.fromkeys(kind(feature) for feature in features))
    except ValueError as exc:
        raise InvalidRequestError(f"features must be {kind.__name__} values: {exc}") from None


class _AsyncResource:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session


class AsyncTrainingSessions(_AsyncResource):
    """Training sessions including samples and recorded GPS routes.

    The API has no operation to retrieve a single session by its ID. To get all details of a
    session, list the day on which it took place with the features you need.
    """

    async def iterate(
        self,
        start: dt.date,
        end: dt.date,
        *,
        features: Iterable[f.TrainingSessionFeature] = (),
    ) -> AsyncGenerator[m.TrainingSession, None]:
        """Yield training sessions as they are loaded.

        Same as :meth:`list`, but keeps only one batch in memory and lets you stop early. If you
        do, close the generator, for example with ``contextlib.aclosing``.
        """
        requested = _check_features(f.TrainingSessionFeature, features)
        for params in window_params(ops.TRAINING_SESSIONS.range_limit, start, end, requested):
            page = await self._session.get(ops.TRAINING_SESSIONS, params)
            for session in page.training_sessions:
                yield session

    async def list(
        self,
        start: dt.date,
        end: dt.date,
        *,
        features: Iterable[f.TrainingSessionFeature] = (),
    ) -> builtins.list[m.TrainingSession]:
        """Return the training sessions in a date range.

        Ranges longer than the API allows are split into several requests: one per 90 days, or
        one per day if any feature is requested.

        Args:
            start: First day.
            end: Day after the last day.
            features: Details to include. Pass ``TrainingSessionFeature`` itself for all.

        """
        return [item async for item in self.iterate(start, end, features=features)]


class AsyncTrainingTargets(_AsyncResource):
    """Planned training sessions and favourites."""

    async def favorites(self) -> list[m.FavoriteTarget]:
        """Return the training targets and routes that the user saved as favourites."""
        return (await self._session.get(ops.FAVORITE_TARGETS)).favorite_target

    async def list(self, start: dt.date, end: dt.date) -> builtins.list[m.TrainingTarget]:
        """Return the training targets in a date range.

        Polar documents no maximum range, so the range is sent as a single request.

        Args:
            start: First day.
            end: Day after the last day.

        """
        targets: builtins.list[m.TrainingTarget] = []
        for params in window_params(ops.TRAINING_TARGETS.range_limit, start, end):
            page = await self._session.get(ops.TRAINING_TARGETS, params)
            targets.extend(page.training_target)
        return targets


class AsyncActivity(_AsyncResource):
    """Daily activity."""

    async def iterate(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.ActivityFeature] = ()
    ) -> AsyncGenerator[m.ActivityDay, None]:
        """Yield activity days as they are loaded. See :meth:`list`."""
        requested = _check_features(f.ActivityFeature, features)
        for params in window_params(ops.ACTIVITY.range_limit, start, end, requested):
            page = await self._session.get(ops.ACTIVITY, params)
            if page.activities:
                for day in page.activities.activity_days:
                    yield day

    async def list(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.ActivityFeature] = ()
    ) -> builtins.list[m.ActivityDay]:
        """Return the days with activity data in a date range.

        Without features, only the dates that have data are returned. Ranges are split into
        requests of 90 days, or one day if any feature is requested.

        Args:
            start: First day.
            end: Day after the last day.
            features: Details to include.

        """
        return [item async for item in self.iterate(start, end, features=features)]


class AsyncCalendar(_AsyncResource):
    """Calendar entries such as notes, feelings and weights."""

    async def iterate(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.CalendarFeature] = ()
    ) -> AsyncGenerator[m.CalendarEntry, None]:
        """Yield calendar entries as they are loaded. See :meth:`list`."""
        requested = _check_features(f.CalendarFeature, features)
        for params in window_params(ops.CALENDAR.range_limit, start, end, requested):
            page = await self._session.get(ops.CALENDAR, params)
            if page.data:
                for entry in page.data.entries:
                    yield entry

    async def list(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.CalendarFeature] = ()
    ) -> builtins.list[m.CalendarEntry]:
        """Return the calendar entries in a date range.

        Ranges are split into requests of 30 days, regardless of the features.

        Args:
            start: First day.
            end: Day after the last day.
            features: Types of entries to return.

        """
        return [item async for item in self.iterate(start, end, features=features)]


class AsyncUserTests(_AsyncResource):
    """Results of fitness, jump, orthostatic, ECG and blood oxygen tests."""

    async def iterate(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.UserTestFeature] = ()
    ) -> AsyncGenerator[m.UserTest, None]:
        """Yield test results as they are loaded. See :meth:`list`."""
        requested = _check_features(f.UserTestFeature, features)
        for params in window_params(ops.USER_TESTS.range_limit, start, end, requested):
            page = await self._session.get(ops.USER_TESTS, params)
            if page.data:
                for test in page.data.tests:
                    yield test

    async def list(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.UserTestFeature] = ()
    ) -> builtins.list[m.UserTest]:
        """Return the test results in a date range.

        Ranges are split into requests of 90 days, or one day if any feature is requested.

        Args:
            start: First day.
            end: Day after the last day.
            features: Details to include.

        """
        return [item async for item in self.iterate(start, end, features=features)]


class AsyncSleep(_AsyncResource):
    """Sleep results."""

    async def iterate(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.SleepFeature] = ()
    ) -> AsyncGenerator[m.NightSleep, None]:
        """Yield nights as they are loaded. See :meth:`list`."""
        requested = _check_features(f.SleepFeature, features)
        for params in window_params(ops.SLEEPS.range_limit, start, end, requested):
            page = await self._session.get(ops.SLEEPS, params)
            for night in page.night_sleeps:
                yield night

    async def list(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.SleepFeature] = ()
    ) -> builtins.list[m.NightSleep]:
        """Return the nights with sleep data in a date range.

        Without features, only the dates that have data are returned. Ranges are split into
        requests of 30 days, or one day if any feature is requested.

        Args:
            start: First day.
            end: Day after the last day.
            features: Details to include.

        """
        return [item async for item in self.iterate(start, end, features=features)]

    async def wake_vectors(self, start: dt.date, end: dt.date) -> builtins.list[m.SleepWakeVector]:
        """Return the transitions between sleep and wake in a date range.

        Polar only provides this data for the last 90 days. Ranges are split into requests of
        7 days.

        Args:
            start: First day.
            end: Day after the last day.

        """
        vectors: builtins.list[m.SleepWakeVector] = []
        for params in window_params(ops.SLEEP_WAKE_VECTORS.range_limit, start, end):
            page = await self._session.get(ops.SLEEP_WAKE_VECTORS, params)
            vectors.extend(page.sleep_wake_vectors)
        return vectors


class AsyncNightlyRecharge(_AsyncResource):
    """Nightly Recharge, Polar's measure of overnight recovery."""

    async def iterate(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.NightlyRechargeFeature] = ()
    ) -> AsyncGenerator[m.NightlyRecharge, None]:
        """Yield results as they are loaded. See :meth:`list`."""
        requested = _check_features(f.NightlyRechargeFeature, features)
        for params in window_params(ops.NIGHTLY_RECHARGE.range_limit, start, end, requested):
            page = await self._session.get(ops.NIGHTLY_RECHARGE, params)
            if page.nightly_recharge_results:
                for result in page.nightly_recharge_results.nightly_recharge_results:
                    yield result

    async def list(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.NightlyRechargeFeature] = ()
    ) -> builtins.list[m.NightlyRecharge]:
        """Return the Nightly Recharge results in a date range.

        Ranges are split into requests of 28 days, or one day if any feature is requested.

        Args:
            start: First day.
            end: Day after the last day.
            features: Details to include.

        """
        return [item async for item in self.iterate(start, end, features=features)]


class AsyncContinuousSamples(_AsyncResource):
    """Samples recorded around the clock."""

    async def iterate_heart_rate(
        self, start: dt.date, end: dt.date
    ) -> AsyncGenerator[m.DailyHeartRateSamples, None]:
        """Yield heart rate samples as they are loaded. See :meth:`heart_rate`."""
        limit = ops.CONTINUOUS_SAMPLES.range_limit
        for params in window_params(limit, start, end, ["heart-rate-samples"]):
            page = await self._session.get(ops.CONTINUOUS_SAMPLES, params)
            if page.continuous_samples:
                for day in page.continuous_samples.heart_rate_samples_per_day:
                    yield day

    async def heart_rate(self, start: dt.date, end: dt.date) -> list[m.DailyHeartRateSamples]:
        """Return continuous heart rate samples, grouped by day and device.

        Ranges are split into requests of 30 days.

        Args:
            start: First day.
            end: Day after the last day.

        """
        return [day async for day in self.iterate_heart_rate(start, end)]


class AsyncPpi(_AsyncResource):
    """Pulse-to-pulse intervals."""

    async def iterate(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.PpiFeature] = ()
    ) -> AsyncGenerator[m.DailyPpiSamples, None]:
        """Yield days as they are loaded. See :meth:`list`."""
        requested = _check_features(f.PpiFeature, features)
        for params in window_params(ops.PPI_SAMPLES.range_limit, start, end, requested):
            page = await self._session.get(ops.PPI_SAMPLES, params)
            for day in page.daily_ppi_samples:
                yield day

    async def list(
        self, start: dt.date, end: dt.date, *, features: Iterable[f.PpiFeature] = ()
    ) -> builtins.list[m.DailyPpiSamples]:
        """Return the days with pulse-to-pulse interval data in a date range.

        Without features, only dates and modification times are returned. Ranges are split into
        requests of 90 days, or one day if any feature is requested.

        Args:
            start: First day.
            end: Day after the last day.
            features: Details to include.

        """
        return [item async for item in self.iterate(start, end, features=features)]


class AsyncSkinContact(_AsyncResource):
    """Skin contact of devices."""

    async def list(self, start: dt.date, end: dt.date) -> builtins.list[m.SkinContactPeriod]:
        """Return the skin contact periods in a date range.

        Ranges are split into requests of 90 days.

        Args:
            start: First day.
            end: Day after the last day.

        """
        periods: builtins.list[m.SkinContactPeriod] = []
        for params in window_params(ops.SKIN_CONTACTS.range_limit, start, end):
            page = await self._session.get(ops.SKIN_CONTACTS, params)
            periods.extend(page.skin_contact_periods)
        return periods


class AsyncTemperature(_AsyncResource):
    """Temperature measurements."""

    async def list(
        self, start: dt.date, end: dt.date
    ) -> builtins.list[m.TemperatureMeasurementPeriod]:
        """Return the temperature measurements in a date range.

        Ranges are split into requests of 90 days.

        Args:
            start: First day.
            end: Day after the last day.

        """
        periods: builtins.list[m.TemperatureMeasurementPeriod] = []
        for params in window_params(ops.TEMPERATURE_MEASUREMENTS.range_limit, start, end):
            page = await self._session.get(ops.TEMPERATURE_MEASUREMENTS, params)
            periods.extend(page.temperature_measurement_period)
        return periods


class AsyncRoutes(_AsyncResource):
    """Planned routes. Recorded routes are part of training sessions."""

    async def get(self, route_id: str | int) -> m.UserRoute:
        """Return a planned route.

        Routes from third parties such as Komoot or Strava are not supported by the API.

        Args:
            route_id: The ``route_id`` of an exercise target, taken from a favourite or a
                training target.

        Raises:
            NotFoundError: If the route does not exist.
            PermissionDeniedError: If the route comes from a third party.

        """
        identifier = str(route_id)
        if not (identifier.isascii() and identifier.isdigit()):
            raise InvalidRequestError("route_id must be a non-negative integer")
        path = ops.ROUTE.path.format(routeId=identifier)
        response = await self._session.get(ops.ROUTE, path=path)
        if response.user_route is None:
            raise ResponseValidationError("The response contains no route")
        return response.user_route


class AsyncSports(_AsyncResource):
    """Sports catalogue and the user's sport profiles."""

    async def profiles(self) -> list[m.UserSportProfile]:
        """Return the user's sport profiles."""
        return (await self._session.get(ops.SPORT_PROFILES)).profiles

    async def profile_catalog(self) -> m.SportProfileCatalog:
        """Return the user's ordered sport profile lists.

        Raises:
            NotFoundError: If the user has no sport profile lists.

        """
        response = await self._session.get(ops.SPORT_PROFILE_CATALOG)
        if response.catalog is None:
            raise ResponseValidationError("The response contains no catalogue")
        return response.catalog

    async def list(self) -> builtins.list[m.Sport]:
        """Return all sports known to Polar.

        Use it to resolve the sport IDs found in other responses. The catalogue rarely changes,
        so keep the result instead of loading it repeatedly.
        """
        return (await self._session.get(ops.SPORTS)).sports


class AsyncAccount(_AsyncResource):
    """Account data and physical information of the user."""

    async def get(self) -> m.AccountData:
        """Return the account data, including physical information and consents."""
        response = await self._session.get(ops.ACCOUNT_DATA)
        if response.account_data is None:
            raise ResponseValidationError("The response contains no account data")
        return response.account_data

    async def profile_picture(
        self, size: m.ProfilePictureSize = m.ProfilePictureSize.MEDIUM
    ) -> m.ProfilePicture:
        """Return the profile picture.

        Raises:
            NotFoundError: If the user has no profile picture.

        """
        try:
            size = m.ProfilePictureSize(size)
        except ValueError as exc:
            raise InvalidRequestError(str(exc)) from None
        response = await self._session.get_raw(
            ops.PROFILE_PICTURE, {"size": size.value}, accept="image/*, application/json"
        )
        return m.ProfilePicture(response.content, response.headers.get("Content-Type"))


class AsyncDevices(_AsyncResource):
    """Devices of the user."""

    async def get(self) -> m.UserDevices:
        """Return device details, registrations and registration history."""
        return await self._session.get(ops.USER_DEVICES)


class AsyncSubscriptions(_AsyncResource):
    """Paid subscriptions of the user."""

    async def list(self) -> builtins.list[m.UserSubscription]:
        """Return the user's subscriptions."""
        container = (await self._session.get(ops.SUBSCRIPTIONS)).user_subscriptions
        return container.user_subscriptions if container else []


class AsyncTelemetry(_AsyncResource):
    """Technical logs of devices and mobile applications.

    The ``iterate_…`` methods follow the pagination of the API. The others return one page and
    accept the ``next_page_token`` of the previous page.
    """

    async def error_logs(self, *, page_token: str | None = None) -> m.ErrorLogsPage:
        """Return one page of device error logs."""
        return await self._session.get(ops.ERROR_LOGS, _page_params(page_token))

    async def iterate_error_logs(self) -> AsyncGenerator[m.ErrorLog, None]:
        """Yield all device error logs."""
        token: str | None = None
        seen: set[str] = set()
        while True:
            page = await self.error_logs(page_token=token)
            for log in page.error_logs:
                yield log
            token = _next_token(seen, page.next_page_token)
            if token is None:
                return

    async def mobile_entries(self, *, page_token: str | None = None) -> m.MobileTelemetryPage:
        """Return one page of mobile application telemetry."""
        return await self._session.get(ops.MOBILE_TELEMETRY, _page_params(page_token))

    async def iterate_mobile_entries(self) -> AsyncGenerator[m.MobileTelemetryGroup, None]:
        """Yield all groups of mobile application telemetry."""
        token: str | None = None
        seen: set[str] = set()
        while True:
            page = await self.mobile_entries(page_token=token)
            for group in page.groups:
                yield group
            token = _next_token(seen, page.next_page_token)
            if token is None:
                return

    async def logs(self, *, page_token: str | None = None) -> m.TelemetryLogsPage:
        """Return one page of device telemetry logs."""
        return await self._session.get(ops.TELEMETRY_LOGS, _page_params(page_token))

    async def iterate_logs(self) -> AsyncGenerator[m.TelemetryLog, None]:
        """Yield all device telemetry logs."""
        token: str | None = None
        seen: set[str] = set()
        while True:
            page = await self.logs(page_token=token)
            for log in page.telemetry_logs:
                yield log
            token = _next_token(seen, page.next_page_token)
            if token is None:
                return


def _page_params(page_token: str | None) -> dict[str, str]:
    return {"pageToken": page_token} if page_token else {}


def _next_token(seen: set[str], following: str | None) -> str | None:
    if not following:
        return None
    if following in seen:
        raise ResponseValidationError("The API returned the same page token twice")
    seen.add(following)
    return following
