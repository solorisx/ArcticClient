"""Continuous (24/7) heart rate samples."""

import datetime as dt

from pydantic import Field

from arcticlink.models._base import Envelope, Items, OpenEnum, ResponseModel
from arcticlink.models.common import DeviceIdReference


class HeartRateTriggerType(OpenEnum):
    """What triggered a heart rate sample."""

    UNKNOWN = "TRIGGER_UNKNOWN"
    TIMED_247 = "TRIGGER_TIMED_247"
    LOW_247 = "TRIGGER_LOW_247"
    HIGH_247 = "TRIGGER_HIGH_247"
    MANUAL = "TRIGGER_MANUAL"


class HeartRateSample(ResponseModel):
    """One continuous heart rate sample."""

    heart_rate: int | None = None
    """In beats per minute."""

    offset_millis: int | None = None
    """Since the start of the day."""

    trigger_type: HeartRateTriggerType | None = None


class DailyHeartRateSamples(ResponseModel):
    """Heart rate samples recorded by one device during a day."""

    date: dt.date
    device_ref: DeviceIdReference | None = None
    state: int | None = None
    """Hash of the underlying sample data. Changes when the samples change."""

    samples: Items[HeartRateSample] = Field(default_factory=list[HeartRateSample])


class ContinuousSamples(Envelope):
    """Container for continuous samples."""

    wrapped_key = "heartRateSamplesPerDay"

    heart_rate_samples_per_day: Items[DailyHeartRateSamples] = Field(
        default_factory=list[DailyHeartRateSamples]
    )


class ContinuousSamplesResponse(Envelope):
    """Response of ``GET /continuous-samples``."""

    wrapped_key = "continuousSamples"
    content_is_object = True

    continuous_samples: ContinuousSamples | None = None
