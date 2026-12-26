"""Optional response parts that can be requested from the API.

Requesting any feature limits most operations to one day per request. The SDK splits longer
ranges automatically, which costs one request per day.
"""

from enum import StrEnum


class TrainingSessionFeature(StrEnum):
    """Features of [`training_sessions.list`][arcticlink._async.resources.AsyncTrainingSessions.list]."""  # noqa: E501

    SAMPLES = "samples"
    TEST_RESULTS = "test-results"
    TRAINING_LOAD_REPORT = "training-load-report"
    LAPS = "laps"
    HILL_SPLITS = "hill-splits"
    ROUTES = "routes"
    STATISTICS = "statistics"
    ZONES = "zones"
    PAUSE_TIMES = "pause-times"
    STRENGTH_TRAINING_RESULTS = "strength-training-results"
    COMMENTS = "comments"
    PHYSICAL_INFO = "physical-info"


class ActivityFeature(StrEnum):
    """Features of [`activity.list`][arcticlink._async.resources.AsyncActivity.list]."""

    SAMPLES = "samples"
    ACTIVITY_TARGET = "activity-target"
    PHYSICAL_INFORMATION = "physical-information"


class CalendarFeature(StrEnum):
    """Entry types of [`calendar.list`][arcticlink._async.resources.AsyncCalendar.list]."""

    NOTES = "notes"
    FEELING = "feeling"
    FEEDBACK = "feedback"
    PERCEIVED_RECOVERY = "perceived-recovery"
    WEIGHT = "weight"
    PHYSICAL_INFORMATION = "physical-information"


class UserTestFeature(StrEnum):
    """Features of [`tests.list`][arcticlink._async.resources.AsyncUserTests.list]."""

    SAMPLES = "samples"


class SleepFeature(StrEnum):
    """Features of [`sleep.list`][arcticlink._async.resources.AsyncSleep.list]."""

    SLEEP_RESULT = "sleep-result"
    ORIGINAL_SLEEP_RESULT = "original-sleep-result"
    SLEEP_EVALUATION = "sleep-evaluation"
    SLEEP_SCORE = "sleep-score"


class PpiFeature(StrEnum):
    """Features of [`ppi.list`][arcticlink._async.resources.AsyncPpi.list]."""

    SAMPLES = "samples"


class NightlyRechargeFeature(StrEnum):
    """Features of [`nightly_recharge.list`][arcticlink._async.resources.AsyncNightlyRecharge.list]."""  # noqa: E501

    SAMPLES = "samples"
