"""Calendar entries."""

from pydantic import Field

from arcticlink.models._base import (
    Envelope,
    Items,
    LocalDatetime,
    OpenEnum,
    ResponseModel,
    UtcDatetime,
)
from arcticlink.models.common import TrainingBackground, TypicalDay, WeightSource


class MuscleSoreness(OpenEnum):
    """Perceived muscle soreness."""

    UNSPECIFIED = "MUSCLE_SORENESS_UNSPECIFIED"
    NONE = "MUSCLE_SORENESS_NONE"
    SOME = "MUSCLE_SORENESS_SOME"
    MUCH = "MUSCLE_SORENESS_MUCH"


class OverallFatigue(OpenEnum):
    """Perceived overall fatigue."""

    UNSPECIFIED = "OVERALL_FATIGUE_UNSPECIFIED"
    NORMAL = "OVERALL_FATIGUE_NORMAL"
    LITTLE = "OVERALL_FATIGUE_LITTLE"
    MUCH = "OVERALL_FATIGUE_MUCH"


class SleepUserRating(OpenEnum):
    """Perceived sleep quality."""

    UNSPECIFIED = "SLEEP_USER_RATING_UNSPECIFIED"
    SLEPT_POORLY = "SLEEP_USER_RATING_SLEPT_POORLY"
    SLEPT_SOMEWHAT_POORLY = "SLEEP_USER_RATING_SLEPT_SOMEWHAT_POORLY"
    SLEPT_NEITHER_POORLY_NOR_WELL = "SLEEP_USER_RATING_SLEPT_NEITHER_POORLY_NOR_WELL"
    SLEPT_SOMEWHAT_WELL = "SLEEP_USER_RATING_SLEPT_SOMEWHAT_WELL"
    SLEPT_WELL = "SLEEP_USER_RATING_SLEPT_WELL"


class CalendarFeedback(ResponseModel):
    """Feedback entry."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    date_time: LocalDatetime | None = None
    value: str | None = None


class CalendarFeeling(ResponseModel):
    """Feeling recorded by the user."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    date_time: LocalDatetime | None = None
    value: float | None = None
    """From 0.0 (best) to 1.0 (worst)."""

    comment: str | None = None


class CalendarNote(ResponseModel):
    """Note written by the user."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    date_time: LocalDatetime | None = None
    value: str | None = None


class PerceivedRecovery(ResponseModel):
    """Recovery as perceived by the user."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    date_time: LocalDatetime | None = None
    muscle_soreness: MuscleSoreness | None = None
    overall_fatigue: OverallFatigue | None = None
    sleep_user_rating: SleepUserRating | None = None


class CalendarWeight(ResponseModel):
    """Weight entry."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    date_time: LocalDatetime | None = None
    value: float | None = None
    """In kilograms."""


class CalendarPhysicalInformation(ResponseModel):
    """Physical information entry."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    date_time: LocalDatetime | None = None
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

    typical_day: TypicalDay | None = None
    weekly_rt_sum: float | None = None
    functional_threshold_power: int | None = None
    """In watts."""


class CalendarEntry(ResponseModel):
    """One calendar entry. Only the parts that apply are set."""

    note: CalendarNote | None = None
    feeling: CalendarFeeling | None = None
    feedback: CalendarFeedback | None = None
    perceived_recovery: PerceivedRecovery | None = None
    weight: CalendarWeight | None = None
    physical_information: CalendarPhysicalInformation | None = None


class CalendarEntries(Envelope):
    """Container for calendar entries."""

    wrapped_key = "entries"

    entries: Items[CalendarEntry] = Field(default_factory=list[CalendarEntry])


class CalendarResponse(Envelope):
    """Response of ``GET /calendar/list``."""

    wrapped_key = "data"
    content_is_object = True

    data: CalendarEntries | None = None
