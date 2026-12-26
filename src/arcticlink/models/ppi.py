"""Pulse-to-pulse interval samples."""

import datetime as dt

from pydantic import Field

from arcticlink.models._base import Envelope, Items, OpenEnum, ResponseModel, UtcDatetime
from arcticlink.models.common import DeviceReference


class PpiTriggerType(OpenEnum):
    """What started a PPI recording."""

    UNDEFINED = "TRIGGER_TYPE_UNDEFINED"
    AUTOMATIC = "TRIGGER_TYPE_AUTOMATIC"
    MANUAL = "TRIGGER_TYPE_MANUAL"


class PpiSample(ResponseModel):
    """One pulse-to-pulse interval."""

    offset_millis: int | None = None
    """Since the start of the day."""

    pp_interval: int | None = None
    """In milliseconds."""

    error_estimate_millis: int | None = None
    skin_contact: bool | None = None
    movement: bool | None = None
    offline: bool | None = None


class PpiTriggerChange(ResponseModel):
    """Change of the recording trigger."""

    trigger_type: PpiTriggerType | None = None
    offset_millis: int | None = None
    """Since the start of the day."""


class DevicePpiSamples(ResponseModel):
    """PPI samples recorded by one device."""

    recording_device: DeviceReference | None = None
    ppi_samples: Items[PpiSample] = Field(default_factory=list[PpiSample])
    recording_trigger_type_changes: Items[PpiTriggerChange] = Field(
        default_factory=list[PpiTriggerChange]
    )


class DailyPpiSamples(ResponseModel):
    """PPI samples of one day."""

    date: dt.date
    modified: UtcDatetime | None = None
    ppi_samples_per_device: Items[DevicePpiSamples] = Field(default_factory=list[DevicePpiSamples])


class PpiSamplesResponse(Envelope):
    """Response of ``GET /ppi-samples``."""

    wrapped_key = "dailyPpiSamples"

    daily_ppi_samples: Items[DailyPpiSamples] = Field(default_factory=list[DailyPpiSamples])
