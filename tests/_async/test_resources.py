import datetime as dt
import math
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import aclosing
from typing import Any

import httpx
import pytest
import respx

from arcticlink import (
    ActivityFeature,
    AsyncAccessLinkClient,
    CalendarFeature,
    InvalidRequestError,
    NightlyRechargeFeature,
    NotFoundError,
    PpiFeature,
    ResponseValidationError,
    SleepFeature,
    TrainingSessionFeature,
    UserTestFeature,
    models,
)

pytestmark = pytest.mark.anyio
Json = Callable[[str], Any]
DAY = dt.date(2026, 3, 2)
NEXT_DAY = dt.date(2026, 3, 3)


def windows(route: respx.Route) -> list[tuple[str, str]]:
    return [
        (
            call.request.url.params["from"].removesuffix("T00:00:00"),
            call.request.url.params["to"].removesuffix("T00:00:00"),
        )
        for call in route.calls
    ]


async def test_training_sessions(api: respx.MockRouter, fixture_json: Json) -> None:
    route = api.get("/training-sessions/list").respond(json=fixture_json("training_sessions"))
    async with AsyncAccessLinkClient("token") as client:
        (session,) = await client.training_sessions.list(
            DAY, NEXT_DAY, features=TrainingSessionFeature
        )
    params = route.calls.last.request.url.params
    assert (params["from"], params["to"]) == ("2026-03-02T00:00:00", "2026-03-03T00:00:00")
    assert params.get_list("features") == [feature.value for feature in TrainingSessionFeature]

    assert session.identifier is not None
    assert session.created == dt.datetime(2026, 3, 2, 18, 31, 5, 120000, tzinfo=dt.UTC)
    assert session.modified == session.created
    assert session.start_time == dt.datetime(2026, 3, 2, 17, 30)
    assert session.recovery_time_millis == 7_200_000
    assert session.training_benefit is models.TrainingBenefit.STEADY_STATE_TRAINING
    assert session.comments == []
    assert session.hill_splits is None
    (exercise,) = session.exercises
    assert exercise.sport is not None
    assert exercise.sport.id == "1"
    assert exercise.samples is not None
    heart_rate, speed = exercise.samples.samples
    assert heart_rate.type is models.SampleType.HEART_RATE
    assert heart_rate.values == [120, 121, 123]
    assert math.isnan(speed.values[1])
    assert exercise.routes is not None
    assert exercise.routes.route is not None
    assert [point.elapsed_millis for point in exercise.routes.route.way_points] == [0, 1000]
    assert exercise.laps is not None
    assert exercise.laps.auto_laps == []


async def test_range_without_features_uses_90_day_windows(api: respx.MockRouter) -> None:
    route = api.get("/training-sessions/list").respond(json={"trainingSessions": []})
    start = dt.date(2025, 1, 1)
    async with AsyncAccessLinkClient("token") as client:
        await client.training_sessions.list(start, start + dt.timedelta(days=90))
        assert windows(route) == [("2025-01-01", "2025-04-01")]
        await client.training_sessions.list(start, start + dt.timedelta(days=181))
    assert windows(route)[1:] == [
        ("2025-01-01", "2025-04-01"),
        ("2025-04-01", "2025-06-30"),
        ("2025-06-30", "2025-07-01"),
    ]
    assert all("features" not in call.request.url.params for call in route.calls)


async def test_range_with_features_uses_one_day_windows(api: respx.MockRouter) -> None:
    route = api.get("/training-sessions/list").respond(json={"trainingSessions": []})
    async with AsyncAccessLinkClient("token") as client:
        await client.training_sessions.list(
            dt.date(2026, 2, 27), DAY, features=[TrainingSessionFeature.LAPS]
        )
    assert windows(route) == [
        ("2026-02-27", "2026-02-28"),
        ("2026-02-28", "2026-03-01"),
        ("2026-03-01", "2026-03-02"),
    ]


async def test_iterate_is_lazy(api: respx.MockRouter, fixture_json: Json) -> None:
    route = api.get("/training-sessions/list").respond(json=fixture_json("training_sessions"))
    async with AsyncAccessLinkClient("token") as client:
        async with aclosing(client.training_sessions.iterate(dt.date(2020, 1, 1), DAY)) as sessions:
            assert (await anext(sessions)).name == "Synthetic run"
        assert route.call_count == 1


@pytest.mark.parametrize(
    ("start", "end"),
    [(DAY, DAY), (NEXT_DAY, DAY), (dt.datetime(2026, 1, 1), NEXT_DAY)],
)
async def test_invalid_ranges(start: dt.date, end: dt.date) -> None:
    async with AsyncAccessLinkClient("token") as client:
        with pytest.raises(InvalidRequestError):
            await client.training_sessions.list(start, end)


async def test_invalid_feature() -> None:
    async with AsyncAccessLinkClient("token") as client:
        with pytest.raises(InvalidRequestError, match="TrainingSessionFeature"):
            await client.training_sessions.list(DAY, NEXT_DAY, features="samples")  # pyright: ignore[reportArgumentType]


type Call = Callable[[AsyncAccessLinkClient, dt.date, dt.date], Awaitable[Any]]


@pytest.mark.parametrize(
    ("path", "days", "call"),
    [
        ("/activity/list", 90, lambda c, s, e: c.activity.list(s, e)),
        (
            "/activity/list",
            1,
            lambda c, s, e: c.activity.list(s, e, features=[ActivityFeature.SAMPLES]),
        ),
        (
            "/calendar/list",
            30,
            lambda c, s, e: c.calendar.list(s, e, features=CalendarFeature),
        ),
        ("/tests/list", 90, lambda c, s, e: c.tests.list(s, e)),
        ("/tests/list", 1, lambda c, s, e: c.tests.list(s, e, features=UserTestFeature)),
        ("/sleeps", 30, lambda c, s, e: c.sleep.list(s, e)),
        ("/sleeps", 1, lambda c, s, e: c.sleep.list(s, e, features=SleepFeature)),
        ("/sleep-wake-vectors", 7, lambda c, s, e: c.sleep.wake_vectors(s, e)),
        ("/nightly-recharge-results", 28, lambda c, s, e: c.nightly_recharge.list(s, e)),
        (
            "/nightly-recharge-results",
            1,
            lambda c, s, e: c.nightly_recharge.list(s, e, features=NightlyRechargeFeature),
        ),
        ("/continuous-samples", 30, lambda c, s, e: c.continuous_samples.heart_rate(s, e)),
        ("/ppi-samples", 90, lambda c, s, e: c.ppi.list(s, e)),
        ("/ppi-samples", 1, lambda c, s, e: c.ppi.list(s, e, features=PpiFeature)),
        ("/skin-contacts", 90, lambda c, s, e: c.skin_contact.list(s, e)),
        ("/temperature-measurements", 90, lambda c, s, e: c.temperature.list(s, e)),
    ],
)
async def test_range_limits(api: respx.MockRouter, path: str, days: int, call: Call) -> None:
    route = api.get(path).respond(json={})
    async with AsyncAccessLinkClient("token") as client:
        assert await call(client, DAY, DAY + dt.timedelta(days=days)) == []
        assert route.call_count == 1
        assert await call(client, DAY, DAY + dt.timedelta(days=days + 1)) == []
    assert route.call_count == 3


@pytest.mark.parametrize(
    ("path", "call"),
    [
        ("/activity/list", lambda c, s, e: c.activity.list(s, e, features=ActivityFeature)),
        ("/continuous-samples", lambda c, s, e: c.continuous_samples.heart_rate(s, e)),
    ],
)
async def test_inclusive_end_is_hidden(api: respx.MockRouter, path: str, call: Call) -> None:
    route = api.get(path).respond(json={})
    async with AsyncAccessLinkClient("token") as client:
        await call(client, DAY, NEXT_DAY)
    assert windows(route) == [("2026-03-02", "2026-03-02")]


@pytest.mark.parametrize(
    ("path", "call"),
    [
        ("/training-sessions/list", lambda c, s, e: c.training_sessions.list(s, e)),
        ("/calendar/list", lambda c, s, e: c.calendar.list(s, e)),
    ],
)
async def test_operations_that_need_timestamps(
    api: respx.MockRouter, path: str, call: Call
) -> None:
    route = api.get(path).respond(json={})
    async with AsyncAccessLinkClient("token") as client:
        await call(client, DAY, NEXT_DAY)
    assert dict(route.calls.last.request.url.params) == {
        "from": "2026-03-02T00:00:00",
        "to": "2026-03-03T00:00:00",
    }


async def test_unknown_structure_is_not_an_empty_result(api: respx.MockRouter) -> None:
    api.get("/sleeps").respond(json={"renamedSleeps": [{"sleepDate": "2026-03-02"}]})
    api.get("/activity/list").respond(json={"renamedDays": [{"date": "2026-03-02"}]})
    async with AsyncAccessLinkClient("token") as client:
        with pytest.raises(ResponseValidationError, match="nightSleeps"):
            await client.sleep.list(DAY, NEXT_DAY)
        with pytest.raises(ResponseValidationError, match="activityDays"):
            await client.activity.list(DAY, NEXT_DAY)


async def test_training_targets(api: respx.MockRouter, fixture_json: Json) -> None:
    route = api.get("/training-target/calendar-targets").respond(
        json=fixture_json("training_targets")
    )
    async with AsyncAccessLinkClient("token") as client:
        (target,) = await client.training_targets.list(DAY, dt.date(2027, 3, 2))
    assert dict(route.calls.last.request.url.params) == {
        "from": "2026-03-02",
        "to": "2027-03-02",
    }
    assert target.session is not None
    assert target.session.start_time is not None
    assert target.session.start_time.to_datetime() == dt.datetime(2026, 3, 5, 18)
    warm_up, repeat = target.exercise[0].phase_or_repeat
    assert warm_up.goal is not None
    assert warm_up.goal.duration == 600_000
    assert repeat.name is None
    assert repeat.repeat_count == 4
    assert repeat.phase_or_repeat[0].name == "Fast"


async def test_favorites_and_routes(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/training-target/favorites").respond(json=fixture_json("favorite_targets"))
    api.get("/routes/701").respond(json=fixture_json("route"))
    async with AsyncAccessLinkClient("token") as client:
        (favorite,) = await client.training_targets.favorites()
        route_id = favorite.exercise[0].route_id
        assert route_id == "701"
        user_route = await client.routes.get(route_id)
    assert user_route.route is not None
    assert user_route.route.sport_id == "1"
    turn, u_turn = user_route.route.route_points[0].instructions
    assert turn.turn is not None
    assert turn.turn.type is models.TurnType.SHARP
    assert u_turn.u_turn is not None
    assert u_turn.turn is None


@pytest.mark.parametrize("route_id", ["", "../user/account-data", "1/2", "-1", "²"])
async def test_invalid_route_id(route_id: str) -> None:
    async with AsyncAccessLinkClient("token") as client:
        with pytest.raises(InvalidRequestError):
            await client.routes.get(route_id)


async def test_activity(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/activity/list").respond(json=fixture_json("activity"))
    async with AsyncAccessLinkClient("token") as client:
        (day,) = await client.activity.list(DAY, NEXT_DAY, features=ActivityFeature)
    assert day.date == DAY
    assert day.target is not None
    assert day.target.min_daily_met_goal == 345.4
    samples = day.activities_per_device[0].activity_samples[0]
    assert samples.step_samples is not None
    assert samples.step_samples.steps == [0, 12, 80]
    assert samples.activity_infos[0].time == dt.time(7, 15)


async def test_calendar(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/calendar/list").respond(json=fixture_json("calendar"))
    async with AsyncAccessLinkClient("token") as client:
        note, recovery, weight = await client.calendar.list(DAY, NEXT_DAY)
    assert note.note is not None
    assert note.note.value == "Synthetic note"
    assert recovery.perceived_recovery is not None
    assert recovery.perceived_recovery.muscle_soreness is models.MuscleSoreness.SOME
    assert weight.weight is not None
    assert weight.weight.value == 60.5


async def test_user_tests(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/tests/list").respond(json=fixture_json("user_tests"))
    async with AsyncAccessLinkClient("token") as client:
        orthostatic, fitness = await client.tests.list(DAY, NEXT_DAY)
    assert orthostatic.orthostatic_test_result is not None
    assert orthostatic.orthostatic_test_result.rr_samples == [900, 910]
    assert fitness.fitness_test_result is not None
    assert fitness.fitness_test_result.fitness_class is models.FitnessClass.GOOD


async def test_sleep(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/sleeps").respond(json=fixture_json("sleeps"))
    api.get("/sleep-wake-vectors").respond(json=fixture_json("sleep_wake_vectors"))
    async with AsyncAccessLinkClient("token") as client:
        (night,) = await client.sleep.list(DAY, NEXT_DAY, features=SleepFeature)
        (vector,) = await client.sleep.wake_vectors(DAY, NEXT_DAY)
    assert night.sleep_result is not None
    hypnogram = night.sleep_result.hypnogram
    assert hypnogram is not None
    assert hypnogram.sleep_start is not None
    assert hypnogram.sleep_start.utcoffset() == dt.timedelta(hours=2)
    assert hypnogram.sleep_goal == dt.timedelta(hours=8)
    assert hypnogram.sleep_state_changes[1].offset_from_start == dt.timedelta(seconds=90.5)
    assert vector.sleep_wake_state_changes[1].new_state is models.SleepWakeState.WAKE


async def test_nightly_recharge(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/nightly-recharge-results").respond(json=fixture_json("nightly_recharge"))
    async with AsyncAccessLinkClient("token") as client:
        (result,) = await client.nightly_recharge.list(DAY, NEXT_DAY)
    assert result.recovery_indicator == 5
    assert result.hrv_samples[0].sample_interval == dt.timedelta(minutes=5)


async def test_continuous_heart_rate(api: respx.MockRouter, fixture_json: Json) -> None:
    route = api.get("/continuous-samples").respond(json=fixture_json("continuous_samples"))
    async with AsyncAccessLinkClient("token") as client:
        (day,) = await client.continuous_samples.heart_rate(DAY, NEXT_DAY)
    assert route.calls.last.request.url.params["features"] == "heart-rate-samples"
    assert day.samples[0].heart_rate == 55


async def test_ppi(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/ppi-samples").respond(json=fixture_json("ppi_samples"))
    async with AsyncAccessLinkClient("token") as client:
        (day,) = await client.ppi.list(DAY, NEXT_DAY, features=PpiFeature)
    assert day.ppi_samples_per_device[0].ppi_samples[0].pp_interval == 1050


async def test_skin_contact_and_temperature(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/skin-contacts").respond(json=fixture_json("skin_contacts"))
    api.get("/temperature-measurements").respond(json=fixture_json("temperature_measurements"))
    async with AsyncAccessLinkClient("token") as client:
        (contact,) = await client.skin_contact.list(DAY, NEXT_DAY)
        (temperature,) = await client.temperature.list(DAY, NEXT_DAY)
    assert contact.skin_contact_changes[0].recording_time_delta_milliseconds == 1000
    assert temperature.sensor_location is models.SensorLocation.DISTAL
    assert temperature.temperature_measurement_samples[0].temperature_celsius == 33.4


async def test_account(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/user/account-data").respond(json=fixture_json("account_data"))
    async with AsyncAccessLinkClient("token") as client:
        account = await client.account.get()
    assert account.physical_information is not None
    assert account.physical_information.sleep_goal == 28_800_000
    assert account.consents[0].accepted


async def test_profile_picture(api: respx.MockRouter) -> None:
    route = api.get("/user/profile-picture").mock(
        side_effect=[
            httpx.Response(200, content=b"image", headers={"Content-Type": "image/png"}),
            httpx.Response(404, json={"errorMessage": "No picture"}),
        ]
    )
    async with AsyncAccessLinkClient("token") as client:
        picture = await client.account.profile_picture(models.ProfilePictureSize.LARGE)
        with pytest.raises(NotFoundError):
            await client.account.profile_picture()
        with pytest.raises(InvalidRequestError):
            await client.account.profile_picture("huge")  # pyright: ignore[reportArgumentType]
    assert picture == models.ProfilePicture(b"image", "image/png")
    assert [call.request.url.params["size"] for call in route.calls] == ["large", "medium"]


async def test_devices(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/user-devices").respond(json=fixture_json("user_devices"))
    async with AsyncAccessLinkClient("token") as client:
        devices = await client.devices.get()
    product = devices.devices_data[0].product_variant
    assert product is not None
    assert product.product_description == "Test Watch"
    assert devices.user_devices_data is not None
    assert len(devices.user_devices_data.active_devices) == 1


async def test_sports(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/sports/list").respond(json=fixture_json("sports"))
    api.get("/sports/profiles").respond(json=fixture_json("sport_profiles"))
    api.get("/sports/profile-list-catalog").respond(json=fixture_json("sport_profile_catalog"))
    async with AsyncAccessLinkClient("token") as client:
        (sport,) = await client.sports.list()
        (profile,) = await client.sports.profiles()
        catalog = await client.sports.profile_catalog()
    assert sport.id is not None
    assert sport.id.id == "1"
    assert sport.localized_names["en"].long_name == "Running"
    assert profile.profile is not None
    assert profile.profile.sport_id == sport.id.id
    assert catalog.lists[0].sport_profile_uuids == [profile.uuid]


async def test_subscriptions(api: respx.MockRouter, fixture_json: Json) -> None:
    api.get("/subscriptions").mock(
        side_effect=[
            httpx.Response(200, json=fixture_json("subscriptions")),
            httpx.Response(200, json={}),
        ]
    )
    async with AsyncAccessLinkClient("token") as client:
        (subscription,) = await client.subscriptions.list()
        assert await client.subscriptions.list() == []
    assert subscription.status is models.SubscriptionStatus.ACTIVE
    assert subscription.subscription_plan is not None
    assert subscription.subscription_plan.duration == "P1M"


async def test_missing_objects_are_reported(api: respx.MockRouter) -> None:
    api.get(path__regex=".*").respond(json={})
    async with AsyncAccessLinkClient("token") as client:
        with pytest.raises(ResponseValidationError):
            await client.account.get()
        with pytest.raises(ResponseValidationError):
            await client.routes.get(1)
        with pytest.raises(ResponseValidationError):
            await client.sports.profile_catalog()


async def test_telemetry_pagination(api: respx.MockRouter, fixture_json: Json) -> None:
    async with AsyncAccessLinkClient("token") as client:
        for path, name, iterate in (
            ("/error-logs", "error_logs", client.telemetry.iterate_error_logs),
            (
                "/mobile-telemetry-entries",
                "mobile_telemetry",
                client.telemetry.iterate_mobile_entries,
            ),
            ("/telemetry-logs", "telemetry_logs", client.telemetry.iterate_logs),
        ):
            page = fixture_json(name)
            route = api.get(path).mock(
                side_effect=[
                    httpx.Response(200, json={**page, "nextPageToken": "next page"}),
                    httpx.Response(200, json={**page, "nextPageToken": ""}),
                ]
            )
            assert len([item async for item in iterate()]) == 2
            assert [dict(call.request.url.params) for call in route.calls] == [
                {},
                {"pageToken": "next page"},
            ]


type Iterate = Callable[[AsyncAccessLinkClient], AsyncGenerator[Any, None]]
TELEMETRY_ITERATORS: list[tuple[str, Iterate]] = [
    ("/error-logs", lambda c: c.telemetry.iterate_error_logs()),
    ("/mobile-telemetry-entries", lambda c: c.telemetry.iterate_mobile_entries()),
    ("/telemetry-logs", lambda c: c.telemetry.iterate_logs()),
]


@pytest.mark.parametrize(("path", "iterate"), TELEMETRY_ITERATORS)
@pytest.mark.parametrize("tokens", [["a", "a"], ["a", "b", "a"], ["a", "b", "c", "b"]])
async def test_cyclic_pagination_is_reported(
    api: respx.MockRouter,
    path: str,
    iterate: Iterate,
    tokens: list[str],
) -> None:
    # A further request would exhaust the responses and fail with another exception.
    route = api.get(path).mock(
        side_effect=[httpx.Response(200, json={"nextPageToken": token}) for token in tokens]
    )
    async with AsyncAccessLinkClient("token") as client:
        with pytest.raises(ResponseValidationError, match="page token"):
            _ = [item async for item in iterate(client)]
        assert [call.request.url.params.get("pageToken") for call in route.calls] == [
            None,
            *tokens[:-1],
        ]


@pytest.mark.parametrize(("path", "iterate"), TELEMETRY_ITERATORS)
async def test_iterations_remember_page_tokens_separately(
    api: respx.MockRouter,
    path: str,
    iterate: Iterate,
) -> None:
    pages = [{"nextPageToken": "a"}, {"nextPageToken": "b"}, {}]
    route = api.get(path).mock(side_effect=[httpx.Response(200, json=page) for page in pages * 2])
    async with AsyncAccessLinkClient("token") as client:
        for _ in range(2):
            assert [item async for item in iterate(client)] == []
    assert route.call_count == 6


async def test_telemetry_iteration_can_stop_early(
    api: respx.MockRouter, fixture_json: Json
) -> None:
    route = api.get("/error-logs").respond(
        json={**fixture_json("error_logs"), "nextPageToken": "a"}
    )
    async with AsyncAccessLinkClient("token") as client:
        async with aclosing(client.telemetry.iterate_error_logs()) as logs:
            await anext(logs)
        assert route.call_count == 1
