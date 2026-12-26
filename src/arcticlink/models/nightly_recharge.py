"""Nightly Recharge results."""

import datetime as dt

from pydantic import Field

from arcticlink.models._base import (
    Envelope,
    Items,
    LocalDatetime,
    ProtoDuration,
    ResponseModel,
    UtcDatetime,
)


class BreathingRateSamples(ResponseModel):
    """Breathing rate samples recorded at a fixed interval."""

    start_time: LocalDatetime | None = None
    sample_interval: ProtoDuration | None = None
    breathing_rate_values: Items[float] = Field(default_factory=list[float])


class HrvSamples(ResponseModel):
    """Heart rate variability samples recorded at a fixed interval."""

    start_time: LocalDatetime | None = None
    sample_interval: ProtoDuration | None = None
    hrv_values: Items[float] = Field(default_factory=list[float])
    """In milliseconds."""


class NightlyRecharge(ResponseModel):
    """Nightly Recharge result of one night."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    ans_status: float | None = None
    """Between -15.7068 and 15.7068. Positive if parasympathetic activity is higher than usual."""

    recovery_indicator: int | None = None
    """From 1 to 6."""

    recovery_indicator_sub_level: int | None = None
    """From 0 to 100."""

    ans_rate: int | None = None
    """From 1 (worst) to 5 (best), relative to the user's usual level."""

    mean_nightly_recovery_rri: int | None = None
    """In milliseconds."""

    mean_nightly_recovery_rmssd: int | None = None
    """In milliseconds."""

    mean_nightly_recovery_respiration_interval: int | None = None
    """In milliseconds."""

    mean_baseline_rri: int | None = None
    """In milliseconds."""

    sd_baseline_rri: int | None = None
    mean_baseline_rmssd: int | None = None
    sd_baseline_rmssd: int | None = None
    mean_baseline_respiration_interval: int | None = None
    """In milliseconds."""

    sd_baseline_respiration_interval: int | None = None
    sleep_tip: str | None = None
    vitality_tip: str | None = None
    exercise_tip: str | None = None
    sleep_result_date: dt.date
    hrv_samples: Items[HrvSamples] = Field(default_factory=list[HrvSamples])
    breathing_rate_samples: Items[BreathingRateSamples] = Field(
        default_factory=list[BreathingRateSamples]
    )


class NightlyRechargeResults(Envelope):
    """Container for Nightly Recharge results."""

    wrapped_key = "nightlyRechargeResults"

    nightly_recharge_results: Items[NightlyRecharge] = Field(default_factory=list[NightlyRecharge])


class NightlyRechargeResponse(Envelope):
    """Response of ``GET /nightly-recharge-results``."""

    wrapped_key = "nightlyRechargeResults"

    nightly_recharge_results: NightlyRechargeResults | None = None
