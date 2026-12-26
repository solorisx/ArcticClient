import datetime as dt
import json
from typing import Any

import httpx
import pytest
from pydantic import TypeAdapter, ValidationError

from arcticlink import ResponseValidationError, models
from arcticlink._http import parse_model
from arcticlink._operations import ALL_OPERATIONS
from arcticlink.models._base import ProtoDuration


def test_unknown_enum_value_is_preserved() -> None:
    sleep = models.SleepStateChange.model_validate(
        {"offsetFromStart": "1s", "newState": "SLEEP_STATE_DREAMING"}
    )
    state = sleep.new_state
    assert isinstance(state, models.SleepState)
    assert state == "SLEEP_STATE_DREAMING"
    assert not state.is_known
    assert models.SleepState.REM.is_known
    assert models.SleepState("SLEEP_STATE_REM") is models.SleepState.REM
    assert json.loads(sleep.model_dump_json(by_alias=True))["newState"] == "SLEEP_STATE_DREAMING"
    assert "SLEEP_STATE_DREAMING" not in list(models.SleepState)


def test_enum_rejects_other_types() -> None:
    with pytest.raises(ValidationError):
        models.SleepStateChange.model_validate({"offsetFromStart": "1s", "newState": 3})


def test_unknown_fields_are_preserved() -> None:
    zone = models.Zone.model_validate(
        {"lowerLimit": 1, "higherLimit": 2, "inZone": 3, "newField": {"a": 1}}
    )
    assert zone.model_extra == {"newField": {"a": 1}}


def test_null_list_is_empty() -> None:
    assert models.Laps.model_validate({"laps": None}).laps == []


def test_omitted_values_are_none() -> None:
    assert models.Zone.model_validate({"lowerLimit": 1}).in_zone is None


def test_records_need_their_date() -> None:
    with pytest.raises(ValidationError):
        models.ActivityDay.model_validate({"activitiesPerDevice": []})


@pytest.mark.parametrize(
    ("model", "documented", "actual"),
    [
        (models.AccountDataResponse, {"accountData": {"consents": []}}, {"consents": []}),
        (
            models.ActivityListResponse,
            {"activities": {"activityDays": [{"date": "2026-03-02"}]}},
            {"activityDays": [{"date": "2026-03-02"}]},
        ),
        (models.CalendarResponse, {"data": {"entries": [{}]}}, {"entries": [{}]}),
        (
            models.ContinuousSamplesResponse,
            {"continuousSamples": {"heartRateSamplesPerDay": [{"date": "2026-03-02"}]}},
            {"heartRateSamplesPerDay": [{"date": "2026-03-02"}]},
        ),
        (
            models.NightlyRechargeResponse,
            {
                "nightlyRechargeResults": {
                    "nightlyRechargeResults": [{"sleepResultDate": "2026-03-02"}]
                }
            },
            {"nightlyRechargeResults": [{"sleepResultDate": "2026-03-02"}]},
        ),
        (
            models.SubscriptionsResponse,
            {"userSubscriptions": {"userSubscriptions": [{}]}},
            {"userSubscriptions": [{}]},
        ),
        (
            models.TemperatureMeasurementsResponse,
            {"temperatureMeasurementPeriod": [{"startTime": "2026-03-02T22:00:00"}]},
            {"temperatureMeasurementPeriods": [{"startTime": "2026-03-02T22:00:00"}]},
        ),
        (models.RouteResponse, {"userRoute": {"id": "a"}}, {"id": "a"}),
        (models.SportsResponse, {"sports": [{}]}, [{}]),
        (models.SportProfilesResponse, {"profiles": [{}]}, [{}]),
        (models.FavoriteTargetsResponse, {"favoriteTarget": [{}]}, [{}]),
        (models.TrainingTargetsResponse, {"trainingTarget": [{}]}, [{}]),
    ],
)
def test_documented_and_actual_structure(
    model: type[models.ResponseModel], documented: object, actual: object
) -> None:
    parsed = model.model_validate(actual)
    assert parsed == model.model_validate(documented)
    assert parsed.model_extra == {}


JSON_OPERATIONS = [
    pytest.param(operation.response_model, operation.path, id=operation.path)
    for operation in ALL_OPERATIONS
    if operation.response_model is not type(None)
]


@pytest.mark.parametrize(("model", "path"), JSON_OPERATIONS)
@pytest.mark.parametrize("content", [[{"date": "2026-03-02"}], {"id": "private"}, "private", None])
def test_unknown_structure_is_rejected(
    model: type[models.ResponseModel], path: str, content: object
) -> None:
    response = httpx.Response(200, json={"unfamiliar": content})
    with pytest.raises(ResponseValidationError, match="none of the expected fields") as caught:
        parse_model(response, model, path)
    assert caught.value.payload == {"unfamiliar": content}
    assert "private" not in str(caught.value)


@pytest.mark.parametrize(
    ("model", "payload"),
    [
        (models.AccountDataResponse, {"accountData": {"unfamiliar": 1}}),
        (models.RouteResponse, {"userRoute": {"unfamiliar": 1}}),
        (models.SportProfileCatalogResponse, {"catalog": {"unfamiliar": 1}}),
        (models.ActivityListResponse, {"activities": {"unfamiliar": 1}}),
    ],
)
def test_unknown_content_of_wrapper_is_rejected(
    model: type[models.ResponseModel], payload: object
) -> None:
    with pytest.raises(ValidationError, match="none of the expected fields"):
        model.model_validate(payload)


@pytest.mark.parametrize(("model", "path"), JSON_OPERATIONS)
def test_empty_response_is_accepted(model: type[models.ResponseModel], path: str) -> None:
    assert parse_model(httpx.Response(200, json={}), model, path).model_extra == {}


@pytest.mark.parametrize(
    ("model", "payload"),
    [
        (models.AccountDataResponse, {"consents": None, "unfamiliar": 1}),
        (models.UserDevices, {"devicesData": [], "unfamiliar": 1}),
        (models.UserDevices, {"userDevicesData": {"unfamiliar": 2}, "unfamiliar": 1}),
        (models.ErrorLogsPage, {"nextPageToken": "", "unfamiliar": 1}),
        (models.MobileTelemetryPage, {"groups": None, "unfamiliar": 1}),
        (models.TelemetryLogsPage, {"telemetryLogs": [], "unfamiliar": 1}),
    ],
)
def test_additional_fields_are_accepted(
    model: type[models.ResponseModel], payload: dict[str, object]
) -> None:
    parsed = model.model_validate(payload)
    if isinstance(parsed, models.AccountDataResponse):
        assert parsed.account_data is not None
        assert parsed.account_data.model_extra == {"unfamiliar": 1}
    else:
        assert parsed.model_extra == {"unfamiliar": 1}


def test_alternative_key_keeps_other_fields() -> None:
    periods = [{"startTime": "2026-03-02T22:00:00"}]
    parsed = models.TemperatureMeasurementsResponse.model_validate(
        {"temperatureMeasurementPeriods": periods, "unfamiliar": {"a": 1}}
    )
    assert len(parsed.temperature_measurement_period) == 1
    assert parsed.model_extra == {"unfamiliar": {"a": 1}}


def test_models_are_immutable() -> None:
    entitlement = models.Entitlement(name="a")
    with pytest.raises(ValidationError):
        entitlement.name = "b"  # pyright: ignore[reportAttributeAccessIssue]


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("0s", dt.timedelta(0)),
        ("28800s", dt.timedelta(hours=8)),
        ("1.500s", dt.timedelta(seconds=1.5)),
        ("-0.000001s", dt.timedelta(microseconds=-1)),
        ("0.123456789s", dt.timedelta(microseconds=123456)),
        (dt.timedelta(1), dt.timedelta(1)),
    ],
)
def test_durations(value: object, expected: dt.timedelta) -> None:
    assert TypeAdapter[dt.timedelta](ProtoDuration).validate_python(value) == expected


@pytest.mark.parametrize("value", ["", "s", "10", "abcs", "NaNs", "Infinitys", "1e30s"])
def test_invalid_durations(value: str) -> None:
    with pytest.raises(ValidationError):
        TypeAdapter[dt.timedelta](ProtoDuration).validate_python(value)


def test_space_separated_timestamps_are_accepted() -> None:
    entity = models.SubscriptionEvent.model_validate(
        {"event": "e", "generatedBy": "g", "createdAt": "2026-01-01 10:12:33.435000"}
    )
    assert entity.created_at == dt.datetime(2026, 1, 1, 10, 12, 33, 435000, tzinfo=dt.UTC)


def test_mobile_telemetry_accepts_object_or_list() -> None:
    group: dict[str, Any] = {
        "mobileApplicationName": "a",
        "mobileApplicationVersion": "1",
        "phoneOsVersion": "1",
        "phoneModel": "m",
        "phoneManufacturer": "p",
    }
    for groups, count in ((group, 1), ([group, group], 2), (None, 0)):
        page = models.MobileTelemetryPage.model_validate({"groups": groups})
        assert len(page.groups) == count


def test_all_models_are_exported() -> None:
    for operation in ALL_OPERATIONS:
        if operation.response_model is not type(None):
            assert operation.response_model.__name__ in models.__all__
    assert all(hasattr(models, name) for name in models.__all__)


def test_every_public_model_is_documented() -> None:
    for name in models.__all__:
        assert getattr(models, name).__doc__, name
