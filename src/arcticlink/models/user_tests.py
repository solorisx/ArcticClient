"""Results of tests performed by the user."""

import datetime as dt

from pydantic import Field

from arcticlink.models._base import (
    Envelope,
    Items,
    LocalDatetime,
    OpenEnum,
    ResponseModel,
    UtcDatetime,
)
from arcticlink.models.common import DeviceReference, TrainingBackground, WeightSource


class EcgHrvLevel(OpenEnum):
    """Heart rate variability compared with the user's baseline."""

    UNKNOWN = "ECG_HRV_LEVEL_UNKNOWN"
    NO_BASELINE = "ECG_HRV_LEVEL_NO_BASELINE"
    BELOW_USUAL = "ECG_HRV_LEVEL_BELOW_USUAL"
    USUAL = "ECG_HRV_LEVEL_USUAL"
    ABOVE_USUAL = "ECG_HRV_LEVEL_ABOVE_USUAL"


class EcgQualityLevel(OpenEnum):
    """Quality of an ECG recording."""

    UNKNOWN = "ECG_QUALITY_UNKNOWN"
    NO_CONTACT = "ECG_QUALITY_NO_CONTACT"
    LOW = "ECG_QUALITY_LOW"
    HIGH = "ECG_QUALITY_HIGH"


class JumpTestType(OpenEnum):
    """Kind of jump test."""

    UNSPECIFIED = "JUMP_TEST_TYPE_UNSPECIFIED"
    SQUAT = "JUMP_TEST_TYPE_SQUAT"
    COUNTER = "JUMP_TEST_TYPE_COUNTER"
    CONTINUOUS = "JUMP_TEST_TYPE_CONTINUOUS"


class RecoveryStatus(OpenEnum):
    """Recovery status of the leg muscles."""

    NOT_AVAILABLE = "NOT_AVAILABLE"
    UNRECOVERED = "UNRECOVERED"
    RECOVERED = "RECOVERED"


class DeviationFromBaseline(OpenEnum):
    """Result compared with the user's baseline."""

    FROM_BASELINE_UNKNOWN = "DEVIATION_FROM_BASELINE_UNKNOWN"
    NO_BASELINE = "DEVIATION_NO_BASELINE"
    BELOW_USUAL = "DEVIATION_BELOW_USUAL"
    USUAL = "DEVIATION_USUAL"
    ABOVE_USUAL = "DEVIATION_ABOVE_USUAL"


class SpO2Class(OpenEnum):
    """Class of the measured blood oxygen level."""

    UNKNOWN = "SPO2_CLASS_UNKNOWN"
    VERY_LOW = "SPO2_CLASS_VERY_LOW"
    LOW = "SPO2_CLASS_LOW"
    NORMAL = "SPO2_CLASS_NORMAL"


class SpO2TestStatus(OpenEnum):
    """Outcome of a blood oxygen test."""

    STATUS_UNKNOWN = "SPO2_TEST_STATUS_UNKNOWN"
    PASSED = "SPO2_TEST_PASSED"
    INCONCLUSIVE_TOO_LOW_QUALITY_IN_SAMPLES = "SPO2_TEST_INCONCLUSIVE_TOO_LOW_QUALITY_IN_SAMPLES"
    INCONCLUSIVE_TOO_LOW_OVERALL_QUALITY = "SPO2_TEST_INCONCLUSIVE_TOO_LOW_OVERALL_QUALITY"
    INCONCLUSIVE_TOO_MANY_MISSING_SAMPLES = "SPO2_TEST_INCONCLUSIVE_TOO_MANY_MISSING_SAMPLES"


class UserTestSex(OpenEnum):
    """Sex, as spelled by the tests endpoint."""

    UNSPECIFIED = "UNSPECIFIED"
    MALE = "MALE"
    FEMALE = "FEMALE"


class FitnessClass(OpenEnum):
    """Fitness class derived from a fitness test."""

    UNSPECIFIED = "UNSPECIFIED"
    ELITE = "ELITE"
    VERY_GOOD = "VERY_GOOD"
    GOOD = "GOOD"
    MODERATE = "MODERATE"
    FAIR = "FAIR"
    LOW = "LOW"
    VERY_LOW = "VERY_LOW"


class UserTestPhysicalInformation(ResponseModel):
    """The user's physical information at the time of the test."""

    birthday: dt.date | None = None
    sex: UserTestSex | None = None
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


class EcgQualityMeasurement(ResponseModel):
    """ECG quality at a point in time."""

    recording_time_delta_ms: int | None = None
    quality_level: EcgQualityLevel | None = None


class EcgSample(ResponseModel):
    """One ECG sample."""

    recording_time_delta_ms: int | None = None
    amplitude_mv: float | None = None


class EcgTestResult(ResponseModel):
    """Result of an ECG test."""

    test_time: LocalDatetime | None = None
    stop_time: LocalDatetime | None = None
    time_zone_offset_minutes: int | None = None
    device_reference: DeviceReference | None = None
    average_heart_rate_bpm: int | None = None
    heart_rate_variability_ms: float | None = None
    heart_rate_variability_level: EcgHrvLevel | None = None
    rri_ms: float | None = None
    pulse_arrival_time_at_contraction_ms: float | None = None
    pulse_arrival_time_at_relaxation_ms: float | None = None
    pulse_transit_time_quality_index: float | None = None
    samples: Items[EcgSample] = Field(default_factory=list[EcgSample])
    quality_measurements: Items[EcgQualityMeasurement] = Field(
        default_factory=list[EcgQualityMeasurement]
    )


class FitnessTestResult(ResponseModel):
    """Result of a fitness test."""

    own_index: int | None = None
    """In ml/kg/min."""

    maximum_heart_rate: int | None = None
    """In beats per minute."""

    average_heart_rate: int | None = None
    """In beats per minute."""

    fitness_class: FitnessClass | None = None
    timezone_offset_minutes: int | None = None
    physical_information: UserTestPhysicalInformation | None = None


class Jump(ResponseModel):
    """One jump."""

    flight_time: int | None = None
    """In milliseconds."""

    contact_time: int | None = None
    """In milliseconds."""


class LegMuscleRecovery(ResponseModel):
    """Leg muscle recovery derived from a jump test."""

    recovery_status: RecoveryStatus | None = None
    low_limit: float | None = None
    baseline: float | None = None


class JumpTestResult(ResponseModel):
    """Result of a jump test."""

    jump_test_type: JumpTestType | None = None
    duration_millis: int | None = None
    leg_muscle_recovery: LegMuscleRecovery | None = None
    jumps: Items[Jump] = Field(default_factory=list[Jump])


class OrthostaticTestResult(ResponseModel):
    """Result of an orthostatic test."""

    rr_avg_supine: int | None = None
    """In milliseconds."""

    rr_min_standup: int | None = None
    """In milliseconds."""

    rr_avg_stand: int | None = None
    """In milliseconds."""

    rr_lt_avg_supine: int | None = None
    """In milliseconds."""

    rr_lt_avg_min_standup: int | None = None
    """In milliseconds."""

    rr_lt_avg_stand: int | None = None
    """In milliseconds."""

    rmssd_supine: int | None = None
    rmssd_lt_avg_supine: int | None = None
    rmssd_stand: int | None = None
    rmssd_lt_avg_stand: int | None = None
    rr_samples: Items[int] = Field(default_factory=list[int])
    """In milliseconds."""

    last_reset_date: LocalDatetime | None = None


class RRRecording(ResponseModel):
    """Beat-to-beat interval recording."""

    maximum_heart_rate: int | None = None
    """In beats per minute."""

    minimum_heart_rate: int | None = None
    """In beats per minute."""

    average_heart_rate: int | None = None
    """In beats per minute."""

    end_time: LocalDatetime | None = None
    rr_samples: Items[int] = Field(default_factory=list[int])
    """In milliseconds."""


class SpO2TestResult(ResponseModel):
    """Result of a blood oxygen test."""

    test_time: LocalDatetime | None = None
    stop_time: LocalDatetime | None = None
    device_reference: DeviceReference | None = None
    time_zone_offset_minutes: int | None = None
    test_status: SpO2TestStatus | None = None
    blood_oxygen_percent: int | None = None
    spo2_class: SpO2Class | None = None
    spo2_value_deviation_from_baseline: DeviationFromBaseline | None = None
    spo2_quality_average_percent: float | None = None
    average_heart_rate_bpm: int | None = None
    heart_rate_variability_ms: float | None = None
    spo2_hrv_deviation_from_baseline: DeviationFromBaseline | None = None
    altitude_meters: float | None = None


class UserTest(ResponseModel):
    """One test. Only the result that applies is set."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    start_time: LocalDatetime
    jump_test_result: JumpTestResult | None = None
    orthostatic_test_result: OrthostaticTestResult | None = None
    fitness_test_result: FitnessTestResult | None = None
    rr_recording: RRRecording | None = None
    ecg_test_result: EcgTestResult | None = None
    spo2_test_result: SpO2TestResult | None = None


class UserTests(Envelope):
    """Container for tests."""

    wrapped_key = "tests"

    tests: Items[UserTest] = Field(default_factory=list[UserTest])


class UserTestsResponse(Envelope):
    """Response of ``GET /tests/list``."""

    wrapped_key = "data"
    content_is_object = True

    data: UserTests | None = None
