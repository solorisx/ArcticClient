"""Temperature measurements."""

from pydantic import Field

from arcticlink.models._base import (
    Envelope,
    Items,
    LocalDatetime,
    OpenEnum,
    ResponseModel,
    UtcDatetime,
)
from arcticlink.models.common import DeviceReference


class SensorLocation(OpenEnum):
    """Body location of a temperature sensor."""

    UNKNOWN = "SL_UNKNOWN"
    DISTAL = "SL_DISTAL"
    PROXIMAL = "SL_PROXIMAL"


class TemperatureMeasurementType(OpenEnum):
    """Kind of temperature measured."""

    UNKNOWN = "TM_UNKNOWN"
    SKIN_TEMPERATURE = "TM_SKIN_TEMPERATURE"
    CORE_TEMPERATURE = "TM_CORE_TEMPERATURE"


class TemperatureSample(ResponseModel):
    """One temperature sample."""

    recording_time_delta_milliseconds: int | None = None
    """Since the start time of the period."""

    temperature_celsius: float | None = None


class TemperatureMeasurementPeriod(ResponseModel):
    """Temperatures measured during a period."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    start_time: LocalDatetime
    stop_time: LocalDatetime | None = None
    measurement_type: TemperatureMeasurementType | None = None
    device_reference: DeviceReference | None = None
    sensor_location: SensorLocation | None = None
    temperature_measurement_samples: Items[TemperatureSample] = Field(
        default_factory=list[TemperatureSample]
    )


class TemperatureMeasurementsResponse(Envelope):
    """Response of ``GET /temperature-measurements``."""

    wrapped_key = "temperatureMeasurementPeriod"
    alternative_keys = frozenset({"temperatureMeasurementPeriods"})

    temperature_measurement_period: Items[TemperatureMeasurementPeriod] = Field(
        default_factory=list[TemperatureMeasurementPeriod]
    )
