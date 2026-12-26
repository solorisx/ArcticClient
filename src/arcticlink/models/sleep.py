"""Sleep results and sleep/wake vectors."""

import datetime as dt

from pydantic import Field

from arcticlink.models._base import (
    Envelope,
    Items,
    LocalDatetime,
    OpenEnum,
    ProtoDuration,
    ResponseModel,
    UtcDatetime,
)
from arcticlink.models.common import DeviceReference


class SleepRating(OpenEnum):
    """Sleep quality rated by the user."""

    UNKNOWN = "SLEEP_RATING_UNKNOWN"
    SLEPT_BAD = "SLEEP_RATING_SLEPT_BAD"
    SLEPT_QUITE_BAD = "SLEEP_RATING_SLEPT_QUITE_BAD"
    SLEPT_NEITHER_BAD_NOR_WELL = "SLEEP_RATING_SLEPT_NEITHER_BAD_NOR_WELL"
    SLEPT_QUITE_WELL = "SLEEP_RATING_SLEPT_QUITE_WELL"
    SLEPT_WELL = "SLEEP_RATING_SLEPT_WELL"


class SleepState(OpenEnum):
    """Sleep stage."""

    WAKE = "SLEEP_STATE_WAKE"
    REM = "SLEEP_STATE_REM"
    NON_REM1 = "SLEEP_STATE_NON_REM1"
    NON_REM2 = "SLEEP_STATE_NON_REM2"
    NON_REM3 = "SLEEP_STATE_NON_REM3"
    UNKNOWN = "SLEEP_STATE_UNKNOWN"


class SleepWakeState(OpenEnum):
    """Whether the user was asleep or awake."""

    SLEEP = "SLEEP_WAKE_STATE_SLEEP"
    WAKE = "SLEEP_WAKE_STATE_WAKE"
    NO_DATA = "SLEEP_WAKE_STATE_NO_DATA"


class SleepType(OpenEnum):
    """Level of detail of a sleep analysis."""

    UNKNOWN = "SLEEP_TYPE_UNKNOWN"
    SLEEP_TIME_ONLY = "SLEEP_TYPE_SLEEP_TIME_ONLY"
    SLEEP_PLUS = "SLEEP_TYPE_SLEEP_PLUS"
    SLEEP_PLUS_STAGES = "SLEEP_TYPE_SLEEP_PLUS_STAGES"


class SleepAnalysis(ResponseModel):
    """Efficiency and continuity of a sleep."""

    efficiency_percent: float | None = None
    """From 0.0 to 100.0."""

    continuity_index: float | None = None
    """From 0.0 to 5.0."""

    continuity_class: int | None = None
    """From 0 to 5."""

    feedback: str | None = None
    """Five digits encoding the feedback, kept as sent by the API."""


class SleepStateChange(ResponseModel):
    """Transition to another sleep stage."""

    offset_from_start: ProtoDuration | None = None
    new_state: SleepState | None = None


class Hypnogram(ResponseModel):
    """Sleep stages over a night."""

    sleep_start: LocalDatetime | None = None
    sleep_end: LocalDatetime | None = None
    alarm_stop_time: LocalDatetime | None = None
    alarm_snooze_times: Items[LocalDatetime] = Field(default_factory=list[LocalDatetime])
    sleep_state_changes: Items[SleepStateChange] = Field(default_factory=list[SleepStateChange])
    sleep_start_offset_seconds: int | None = None
    sleep_end_offset_seconds: int | None = None
    sleep_rating: SleepRating | None = None
    sleep_goal: ProtoDuration | None = None
    birthday: dt.date | None = None
    device_reference: DeviceReference | None = None
    battery_ran_out: bool | None = None


class SleepInterruptions(ResponseModel):
    """Interruptions during a sleep."""

    total_duration: ProtoDuration | None = None
    long_duration: ProtoDuration | None = None
    short_duration: ProtoDuration | None = None
    total_count: int | None = None
    long_count: int | None = None
    short_count: int | None = None


class SleepPhaseDurations(ResponseModel):
    """Time spent in each sleep phase."""

    wake: ProtoDuration | None = None
    rem: ProtoDuration | None = None
    light: ProtoDuration | None = None
    deep: ProtoDuration | None = None
    unknown: ProtoDuration | None = None
    rem_percentage: float | None = None
    deep_percentage: float | None = None


class SleepCycle(ResponseModel):
    """Start of a sleep cycle."""

    seconds_from_sleep_start: int | None = None
    sleep_depth_at_cycle_start: float | None = None
    """From 0.0 to 2.0."""


class SleepEvaluation(ResponseModel):
    """Evaluation of a sleep."""

    sleep_type: SleepType | None = None
    sleep_span: ProtoDuration | None = None
    asleep_duration: ProtoDuration | None = None
    age: float | None = None
    analysis: SleepAnalysis | None = None
    interruptions: SleepInterruptions | None = None
    phase_durations: SleepPhaseDurations | None = None


class SleepResult(ResponseModel):
    """Hypnogram and cycles of a sleep."""

    hypnogram: Hypnogram | None = None
    sleep_cycles: Items[SleepCycle] = Field(default_factory=list[SleepCycle])


class SleepScore(ResponseModel):
    """Sleep score and its components."""

    created: UtcDatetime | None = None
    last_modified: UtcDatetime | None = None
    sleep_score: float | None = None
    """From 1 to 100."""

    sleep_time_own_target_score: float | None = None
    sleep_time_recommendation_score: float | None = None
    continuity_score: float | None = None
    efficiency_score: float | None = None
    rem_score: float | None = None
    n3_score: float | None = None
    long_interruptions_time_score: float | None = None
    group_duration_score: float | None = None
    group_solidity_score: float | None = None
    group_refresh_score: float | None = None
    score_rate: int | None = None
    """From 1 (worst) to 5 (best), relative to the user's usual level."""


class NightSleep(ResponseModel):
    """Sleep data of one night."""

    sleep_date: dt.date
    sleep_result: SleepResult | None = None
    original_sleep_result: SleepResult | None = None
    """Only set when the user has edited the sleep."""

    sleep_score: SleepScore | None = None
    sleep_evaluation: SleepEvaluation | None = None


class SleepWakeStateChange(ResponseModel):
    """Transition between sleep and wake."""

    start_offset: int | None = None
    """Milliseconds since the start of the day."""

    new_state: SleepWakeState | None = None


class SleepWakeVector(ResponseModel):
    """Sleep/wake transitions of one day."""

    date: dt.date
    device_reference: DeviceReference | None = None
    sleep_wake_state_changes: Items[SleepWakeStateChange] = Field(
        default_factory=list[SleepWakeStateChange]
    )


class SleepWakeVectorsResponse(Envelope):
    """Response of ``GET /sleep-wake-vectors``."""

    wrapped_key = "sleepWakeVectors"

    sleep_wake_vectors: Items[SleepWakeVector] = Field(default_factory=list[SleepWakeVector])


class SleepsResponse(Envelope):
    """Response of ``GET /sleeps``."""

    wrapped_key = "nightSleeps"

    night_sleeps: Items[NightSleep] = Field(default_factory=list[NightSleep])
