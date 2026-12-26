"""Skin contact periods."""

from pydantic import Field

from arcticlink.models._base import Envelope, Items, LocalDatetime, ResponseModel, UtcDatetime
from arcticlink.models.common import DeviceReference


class SkinContactChange(ResponseModel):
    """Change of the skin contact state."""

    recording_time_delta_milliseconds: int | None = None
    """Since the start time of the period."""

    skin_contact: bool | None = None


class SkinContactPeriod(ResponseModel):
    """Skin contact recorded during a period."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    start_time: LocalDatetime
    stop_time: LocalDatetime | None = None
    device_reference: DeviceReference | None = None
    skin_contact_changes: Items[SkinContactChange] = Field(default_factory=list[SkinContactChange])


class SkinContactResponse(Envelope):
    """Response of ``GET /skin-contacts``."""

    wrapped_key = "skinContactPeriods"

    skin_contact_periods: Items[SkinContactPeriod] = Field(default_factory=list[SkinContactPeriod])
