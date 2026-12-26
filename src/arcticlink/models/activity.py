"""Daily activity."""

import datetime as dt

from pydantic import Field

from arcticlink.models._base import Envelope, Items, OpenEnum, ResponseModel
from arcticlink.models.common import (
    DeviceIdReference,
    Sex,
    TrainingBackground,
    WeightSource,
)


class ActivityClass(OpenEnum):
    """Intensity class of detected activity."""

    UNKNOWN = "ACTIVITY_CLASS_UNKNOWN"
    SLEEP = "ACTIVITY_CLASS_SLEEP"
    SEDENTARY = "ACTIVITY_CLASS_SEDENTARY"
    LIGHT = "ACTIVITY_CLASS_LIGHT"
    CONTINUOUS_MODERATE = "ACTIVITY_CLASS_CONTINUOUS_MODERATE"
    INTERMITTENT_MODERATE = "ACTIVITY_CLASS_INTERMITTENT_MODERATE"
    CONTINUOUS_VIGOROUS = "ACTIVITY_CLASS_CONTINUOUS_VIGOROUS"
    INTERMITTENT_VIGOROUS = "ACTIVITY_CLASS_INTERMITTENT_VIGOROUS"
    NON_WEAR = "ACTIVITY_CLASS_NON_WEAR"
    NO_DATA = "ACTIVITY_CLASS_NO_DATA"


class ActivityInfo(ResponseModel):
    """Change of activity class."""

    activity_class: ActivityClass | None = None
    time: dt.time | None = None
    factor: float | None = None


class ActivityTarget(ResponseModel):
    """Activity target of a day."""

    min_daily_met_goal: float | None = None


class InactivityInfo(ResponseModel):
    """A detected period of inactivity."""

    time: dt.time | None = None


class MetSamples(ResponseModel):
    """MET values in fixed-size buckets."""

    start_time: dt.time | None = None
    interval: int | None = None
    """Bucket size in milliseconds."""

    mets: Items[float] = Field(default_factory=list[float])


class StepSamples(ResponseModel):
    """Step counts in fixed-size buckets."""

    start_time: dt.time | None = None
    interval: int | None = None
    """Bucket size in milliseconds."""

    steps: Items[int] = Field(default_factory=list[int])


class SportInfo(ResponseModel):
    """Change of the sport activity factor."""

    factor: float | None = None
    time: dt.time | None = None


class RecordedActivity(ResponseModel):
    """One recorded block of activity data."""

    sport_infos: Items[SportInfo] = Field(default_factory=list[SportInfo])
    activity_infos: Items[ActivityInfo] = Field(default_factory=list[ActivityInfo])
    inactivity_infos: Items[InactivityInfo] = Field(default_factory=list[InactivityInfo])
    step_samples: StepSamples | None = None
    met_samples: MetSamples | None = None


class DeviceActivity(ResponseModel):
    """Activity recorded by one device during a day."""

    device_reference: DeviceIdReference | None = None
    activity_samples: Items[RecordedActivity] = Field(default_factory=list[RecordedActivity])


class ActivityPhysicalInformation(ResponseModel):
    """The user's physical information on the activity day."""

    birthday: dt.date | None = None
    sex: Sex | None = None
    height: float | None = None
    """In centimetres."""

    weight: float | None = None
    """In kilograms."""

    maximum_heart_rate: int | None = None
    """In beats per minute."""

    resting_heart_rate: int | None = None
    """In beats per minute."""

    aerobic_threshold: int | None = None
    """In beats per minute."""

    anaerobic_threshold: int | None = None
    """In beats per minute."""

    vo2_max: int | None = None
    """In ml/kg/min."""

    training_background: TrainingBackground | None = None
    weight_source: WeightSource | None = None
    sleep_goal: int | None = None
    """In milliseconds."""


class ActivityDay(ResponseModel):
    """Activity data of one day."""

    date: dt.date
    target: ActivityTarget | None = None
    physical_information: ActivityPhysicalInformation | None = None
    activities_per_device: Items[DeviceActivity] = Field(default_factory=list[DeviceActivity])


class Activities(Envelope):
    """Container for activity days."""

    wrapped_key = "activityDays"

    activity_days: Items[ActivityDay] = Field(default_factory=list[ActivityDay])


class ActivityListResponse(Envelope):
    """Response of ``GET /activity/list``."""

    wrapped_key = "activities"
    content_is_object = True

    activities: Activities | None = None
