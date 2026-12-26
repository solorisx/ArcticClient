"""Training sessions, exercises, samples and recorded routes."""

import datetime as dt

from pydantic import Field

from arcticlink.models._base import (
    Envelope,
    Items,
    LocalDatetime,
    OpenEnum,
    ResourceId,
    ResponseModel,
    UtcDatetime,
)
from arcticlink.models.common import Sex, SportReference, TrainingBackground


class SessionTypicalDay(OpenEnum):
    """Typical-day setting, as spelled by the training session endpoint."""

    UNSPECIFIED = "TYPICAL_DAY_UNSPECIFIED"
    MOSTLY_SITTING = "TYPICAL_DAY_MOSTLY_SITTING"
    TYPICAL_DAY_MOSTLY_STANDING = "TYPICAL_DAY_TYPICAL_DAY_MOSTLY_STANDING"
    MOSTLY_MOVING = "TYPICAL_DAY_MOSTLY_MOVING"


class SessionWeightSource(OpenEnum):
    """Weight source, as spelled by the training session endpoint."""

    UNSPECIFIED = "WEIGHT_SOURCE_UNSPECIFIED"
    SOURCE_DEFAULT = "WEIGHT_SOURCE_SOURCE_DEFAULT"
    SOURCE_ESTIMATE = "WEIGHT_SOURCE_SOURCE_ESTIMATE"
    SOURCE_USER = "WEIGHT_SOURCE_SOURCE_USER"
    SOURCE_MEASURED = "WEIGHT_SOURCE_SOURCE_MEASURED"
    SOURCE_KEEP = "WEIGHT_SOURCE_SOURCE_KEEP"


class MaximumAerobicSpeedOrigin(OpenEnum):
    """Where a maximum aerobic speed value came from."""

    UNSPECIFIED = "MAXIMUM_AEROBIC_SPEED_SOURCE_UNSPECIFIED"
    ESTIMATE = "MAXIMUM_AEROBIC_SPEED_SOURCE_ESTIMATE"
    USER = "MAXIMUM_AEROBIC_SPEED_SOURCE_USER"


class SampleSourceType(OpenEnum):
    """Sensor or algorithm that produced a sample."""

    UNSPECIFIED = "SAMPLE_SOURCE_TYPE_UNSPECIFIED"
    WRIST_METRICS = "SAMPLE_SOURCE_TYPE_WRIST_METRICS"
    CHEST_METRICS = "SAMPLE_SOURCE_TYPE_CHEST_METRICS"
    UPPER_BACK_METRICS = "SAMPLE_SOURCE_TYPE_UPPER_BACK_METRICS"
    COMBINED_CHEST_METRICS_AND_GPS = "SAMPLE_SOURCE_TYPE_COMBINED_CHEST_METRICS_AND_GPS"
    COMBINED_UPPER_BACK_METRICS_AND_GPS = "SAMPLE_SOURCE_TYPE_COMBINED_UPPER_BACK_METRICS_AND_GPS"
    UNDEFINED = "SAMPLE_SOURCE_TYPE_UNDEFINED"
    OFFLINE = "SAMPLE_SOURCE_TYPE_OFFLINE"
    HEART_RATE = "SAMPLE_SOURCE_TYPE_HEART_RATE"
    HEART_RATE_BLE = "SAMPLE_SOURCE_TYPE_HEART_RATE_BLE"
    HEART_RATE_5_KHZ = "SAMPLE_SOURCE_TYPE_HEART_RATE_5_KHZ"
    HEART_RATE_OPTICAL = "SAMPLE_SOURCE_TYPE_HEART_RATE_OPTICAL"
    GPS = "SAMPLE_SOURCE_TYPE_GPS"
    STRIDE = "SAMPLE_SOURCE_TYPE_STRIDE"
    BIKE_PEDAL = "SAMPLE_SOURCE_TYPE_BIKE_PEDAL"
    BIKE_WHEEL = "SAMPLE_SOURCE_TYPE_BIKE_WHEEL"
    BIKE_CRANK = "SAMPLE_SOURCE_TYPE_BIKE_CRANK"


class CompletedRoundType(OpenEnum):
    """Kind of strength training round."""

    UNSPECIFIED = "COMPLETED_ROUND_TYPE_UNSPECIFIED"
    AMRAP = "COMPLETED_ROUND_TYPE_AMRAP"
    EMOM = "COMPLETED_ROUND_TYPE_EMOM"
    NORMAL = "COMPLETED_ROUND_TYPE_NORMAL"


class WorkoutPhase(OpenEnum):
    """Phase of a strength workout."""

    UNSPECIFIED = "WORKOUT_PHASE_UNSPECIFIED"
    WARMUP = "WORKOUT_PHASE_WARMUP"
    WORK = "WORKOUT_PHASE_WORK"
    COOLDOWN = "WORKOUT_PHASE_COOLDOWN"


class CompletedSetType(OpenEnum):
    """Kind of strength training set."""

    UNSPECIFIED = "SET_TYPE_UNSPECIFIED"
    WORK = "SET_TYPE_WORK"
    RECOVERY = "SET_TYPE_RECOVERY"
    HR_RECOVERY = "SET_TYPE_HR_RECOVERY"


class ResistanceType(OpenEnum):
    """Kind of resistance used in a set."""

    UNSPECIFIED = "RESISTANCE_UNSPECIFIED"
    BODY_WEIGHT = "RESISTANCE_BODY_WEIGHT"


class HillType(OpenEnum):
    """Direction of a hill split."""

    UNKNOWN = "HILL_TYPE_UNKNOWN"
    UPHILL = "HILL_TYPE_UPHILL"
    DOWNHILL = "HILL_TYPE_DOWNHILL"


class SampleType(OpenEnum):
    """Measurement carried by a fixed-interval sample series."""

    UNKNOWN_INTERVAL = "UNKNOWN_INTERVAL"
    ALTITUDE = "ALTITUDE"
    SPEED = "SPEED"
    DISTANCE = "DISTANCE"
    TEMPERATURE = "TEMPERATURE"
    FORWARD_ACCELERATION = "FORWARD_ACCELERATION"
    LEFT_RIGHT_BALANCE = "LEFT_RIGHT_BALANCE"
    HEART_RATE = "HEART_RATE"
    CADENCE = "CADENCE"
    STRIDE_LENGTH = "STRIDE_LENGTH"
    MOVING_TYPE = "MOVING_TYPE"
    LEFT_CRANK_CURRENT_POWER = "LEFT_CRANK_CURRENT_POWER"
    LEFT_CRANK_CUMULATIVE_REVOLUTIONS = "LEFT_CRANK_CUMULATIVE_REVOLUTIONS"
    LEFT_CRANK_CUMULATIVE_TIMESTAMP_MILLIS = "LEFT_CRANK_CUMULATIVE_TIMESTAMP_MILLIS"
    LEFT_CRANK_FORCE_MAGNITUDE_MIN = "LEFT_CRANK_FORCE_MAGNITUDE_MIN"
    LEFT_CRANK_FORCE_MAGNITUDE_MAX = "LEFT_CRANK_FORCE_MAGNITUDE_MAX"
    LEFT_CRANK_FORCE_MAGNITUDE_MIN_ANGLE = "LEFT_CRANK_FORCE_MAGNITUDE_MIN_ANGLE"
    LEFT_CRANK_FORCE_MAGNITUDE_MAX_ANGLE = "LEFT_CRANK_FORCE_MAGNITUDE_MAX_ANGLE"
    LEFT_CRANK_BOTTOM_DEAD_SPOT_ANGLE = "LEFT_CRANK_BOTTOM_DEAD_SPOT_ANGLE"
    LEFT_CRANK_TOP_DEAD_SPOT_ANGLE = "LEFT_CRANK_TOP_DEAD_SPOT_ANGLE"
    RIGHT_CRANK_CURRENT_POWER = "RIGHT_CRANK_CURRENT_POWER"
    RIGHT_CRANK_CUMULATIVE_REVOLUTIONS = "RIGHT_CRANK_CUMULATIVE_REVOLUTIONS"
    RIGHT_CRANK_CUMULATIVE_TIMESTAMP_MILLIS = "RIGHT_CRANK_CUMULATIVE_TIMESTAMP_MILLIS"
    RIGHT_CRANK_FORCE_MAGNITUDE_MIN = "RIGHT_CRANK_FORCE_MAGNITUDE_MIN"
    RIGHT_CRANK_FORCE_MAGNITUDE_MAX = "RIGHT_CRANK_FORCE_MAGNITUDE_MAX"
    RIGHT_CRANK_FORCE_MAGNITUDE_MIN_ANGLE = "RIGHT_CRANK_FORCE_MAGNITUDE_MIN_ANGLE"
    RIGHT_CRANK_FORCE_MAGNITUDE_MAX_ANGLE = "RIGHT_CRANK_FORCE_MAGNITUDE_MAX_ANGLE"
    RIGHT_CRANK_BOTTOM_DEAD_SPOT_ANGLE = "RIGHT_CRANK_BOTTOM_DEAD_SPOT_ANGLE"
    RIGHT_CRANK_TOP_DEAD_SPOT_ANGLE = "RIGHT_CRANK_TOP_DEAD_SPOT_ANGLE"
    BODY_TEMPERATURE = "BODY_TEMPERATURE"


class RunningTestCategory(OpenEnum):
    """Kind of running test performed."""

    UNKNOWN = "RUNNING_TEST_CATEGORY_UNKNOWN"
    MAXIMAL = "RUNNING_TEST_CATEGORY_MAXIMAL"
    SUBMAXIMAL = "RUNNING_TEST_CATEGORY_SUBMAXIMAL"
    FAILED = "RUNNING_TEST_CATEGORY_FAILED"


class StatisticsType(OpenEnum):
    """Measurement summarised by a statistics entry."""

    UNSPECIFIED = "STATISTICS_TYPE_UNSPECIFIED"
    CADENCE = "STATISTICS_TYPE_CADENCE"
    HEART_RATE = "STATISTICS_TYPE_HEART_RATE"
    INCLINE = "STATISTICS_TYPE_INCLINE"
    POWER = "STATISTICS_TYPE_POWER"
    SPEED = "STATISTICS_TYPE_SPEED"
    STRIDE_LENGTH = "STATISTICS_TYPE_STRIDE_LENGTH"
    ALTITUDE = "STATISTICS_TYPE_ALTITUDE"
    LEFT_RIGHT_BALANCE = "STATISTICS_TYPE_LEFT_RIGHT_BALANCE"
    BODY_TEMPERATURE = "STATISTICS_TYPE_BODY_TEMPERATURE"


class PoolUnit(OpenEnum):
    """Unit in which the pool length was configured."""

    UNSPECIFIED = "POOL_UNIT_UNSPECIFIED"
    METERS = "POOL_UNIT_METERS"
    YARDS = "POOL_UNIT_YARDS"


class LoadInterpretation(OpenEnum):
    """Verbal interpretation of a training load value."""

    UNKNOWN = "LOAD_INTERPRETATION_UNKNOWN"
    VERY_LOW = "LOAD_INTERPRETATION_VERY_LOW"
    LOW = "LOAD_INTERPRETATION_LOW"
    MEDIUM = "LOAD_INTERPRETATION_MEDIUM"
    HIGH = "LOAD_INTERPRETATION_HIGH"
    VERY_HIGH = "LOAD_INTERPRETATION_VERY_HIGH"
    NOT_AVAILABLE = "LOAD_INTERPRETATION_NOT_AVAILABLE"


class SessionRpe(OpenEnum):
    """Rate of perceived exertion given to a session."""

    UNKNOWN = "RPE_UNKNOWN"
    NONE = "RPE_NONE"
    EASY = "RPE_EASY"
    LIGHT = "RPE_LIGHT"
    FAIRLY_BRISK = "RPE_FAIRLY_BRISK"
    BRISK = "RPE_BRISK"
    MODERATE = "RPE_MODERATE"
    FAIRLY_HARD = "RPE_FAIRLY_HARD"
    HARD = "RPE_HARD"
    EXHAUSTING = "RPE_EXHAUSTING"
    EXTREME = "RPE_EXTREME"


class TrainingBenefit(OpenEnum):
    """Training benefit assigned to a session."""

    UNSPECIFIED = "TRAINING_BENEFIT_UNSPECIFIED"
    NONE = "TRAINING_BENEFIT_NONE"
    RECOVERY_TRAINING = "TRAINING_BENEFIT_RECOVERY_TRAINING"
    BASIC_TRAINING = "TRAINING_BENEFIT_BASIC_TRAINING"
    BASIC_TRAINING_LONG = "TRAINING_BENEFIT_BASIC_TRAINING_LONG"
    BASIC_AND_STEADY_STATE_TRAINING = "TRAINING_BENEFIT_BASIC_AND_STEADY_STATE_TRAINING"
    BASIC_AND_STEADY_STATE_TRAINING_LONG = "TRAINING_BENEFIT_BASIC_AND_STEADY_STATE_TRAINING_LONG"
    STEADY_STATE_TRAINING = "TRAINING_BENEFIT_STEADY_STATE_TRAINING"
    STEADY_STATE_AND_BASIC_TRAINING = "TRAINING_BENEFIT_STEADY_STATE_AND_BASIC_TRAINING"
    STEADY_STATE_AND_BASIC_TRAINING_LONG = "TRAINING_BENEFIT_STEADY_STATE_AND_BASIC_TRAINING_LONG"
    STEADY_STATE_TRAINING_PLUS = "TRAINING_BENEFIT_STEADY_STATE_TRAINING_PLUS"
    STEADY_STATE_AND_TEMPO_TRAINING = "TRAINING_BENEFIT_STEADY_STATE_AND_TEMPO_TRAINING"
    TEMPO_AND_STEADY_STATE_TRAINING = "TRAINING_BENEFIT_TEMPO_AND_STEADY_STATE_TRAINING"
    TEMPO_TRAINING = "TRAINING_BENEFIT_TEMPO_TRAINING"
    TEMPO_TRAINING_PLUS = "TRAINING_BENEFIT_TEMPO_TRAINING_PLUS"
    TEMPO_AND_MAXIMUM_TRAINING = "TRAINING_BENEFIT_TEMPO_AND_MAXIMUM_TRAINING"
    MAXIMUM_TRAINING = "TRAINING_BENEFIT_MAXIMUM_TRAINING"
    MAXIMUM_AND_TEMPO_TRAINING = "TRAINING_BENEFIT_MAXIMUM_AND_TEMPO_TRAINING"
    MAXIMUM_TRAINING_PLUS = "TRAINING_BENEFIT_MAXIMUM_TRAINING_PLUS"


class TrainingStartTrigger(OpenEnum):
    """How the recording was started."""

    TRIGGER_UNSPECIFIED = "TRAINING_START_TRIGGER_UNSPECIFIED"
    MANUAL = "TRAINING_START_MANUAL"
    AUTOMATIC_TRAINING_DETECTION = "TRAINING_START_AUTOMATIC_TRAINING_DETECTION"


class WalkingFitnessClass(OpenEnum):
    """Fitness class derived from a walking test."""

    UNRECOGNIZED = "VO2MAX_FITNESS_CLASS_UNRECOGNIZED"
    VERY_LOW = "VO2MAX_FITNESS_CLASS_VERY_LOW"
    LOW = "VO2MAX_FITNESS_CLASS_LOW"
    FAIR = "VO2MAX_FITNESS_CLASS_FAIR"
    MODERATE = "VO2MAX_FITNESS_CLASS_MODERATE"
    GOOD = "VO2MAX_FITNESS_CLASS_GOOD"
    VERY_GOOD = "VO2MAX_FITNESS_CLASS_VERY_GOOD"
    ELITE = "VO2MAX_FITNESS_CLASS_ELITE"


class WalkingTestCategory(OpenEnum):
    """Kind of walking test performed."""

    UNKNOWN = "WALKING_TEST_CATEGORY_UNKNOWN"
    FAILED = "WALKING_TEST_CATEGORY_FAILED"
    TIMED_15_MIN = "WALKING_TEST_CATEGORY_TIMED_15_MIN"


class ZoneType(OpenEnum):
    """Quantity a set of training zones refers to."""

    UNSPECIFIED = "ZONE_TYPE_UNSPECIFIED"
    HEART_RATE = "ZONE_TYPE_HEART_RATE"
    POWER = "ZONE_TYPE_POWER"
    SPEED = "ZONE_TYPE_SPEED"
    FIT_FAT = "ZONE_TYPE_FIT_FAT"


class CyclingFitnessClass(OpenEnum):
    """Fitness class derived from a cycling test."""

    UNRECOGNIZED = "FITNESS_CLASS_UNRECOGNIZED"
    UNTRAINED = "FITNESS_CLASS_UNTRAINED"
    FAIR = "FITNESS_CLASS_FAIR"
    MODERATE = "FITNESS_CLASS_MODERATE"
    GOOD = "FITNESS_CLASS_GOOD"
    VERY_GOOD = "FITNESS_CLASS_VERY_GOOD"
    EXCELLENT = "FITNESS_CLASS_EXCELLENT"
    EXCEPTIONAL = "FITNESS_CLASS_EXCEPTIONAL"
    WORLD_CLASS = "FITNESS_CLASS_WORLD_CLAS"


class SwimmingPhaseStyle(OpenEnum):
    """Swimming style of a phase."""

    OTHER = "OTHER"
    TURN = "TURN"
    OTHER_SWIMMING = "OTHER_SWIMMING"
    FREESTYLE = "FREESTYLE"
    BREASTSTROKE = "BREASTSTROKE"
    BACKSTROKE = "BACKSTROKE"
    BUTTERFLY = "BUTTERFLY"
    DRILL = "DRILL"


class SwimmingStyle(OpenEnum):
    """Swimming style of a statistics entry."""

    UNSPECIFIED = "SWIMMING_STYLE_UNSPECIFIED"
    OTHER = "SWIMMING_STYLE_OTHER"
    TURN = "SWIMMING_STYLE_TURN"
    OTHER_SWIMMING = "SWIMMING_STYLE_OTHER_SWIMMING"
    FREESTYLE = "SWIMMING_STYLE_FREESTYLE"
    BREASTSTROKE = "SWIMMING_STYLE_BREASTSTROKE"
    BACKSTROKE = "SWIMMING_STYLE_BACKSTROKE"
    BUTTERFLY = "SWIMMING_STYLE_BUTTERFLY"


class Waypoint(ResponseModel):
    """A recorded GPS point."""

    longitude: float | None = None
    """In degrees."""

    latitude: float | None = None
    """In degrees."""

    altitude: float | None = None
    """In metres."""

    elapsed_millis: int | None = None
    """Since the start time of the route."""


class RecordedRoute(ResponseModel):
    """GPS track recorded during an exercise."""

    start_time: LocalDatetime | None = None
    way_points: Items[Waypoint] = Field(default_factory=list[Waypoint])


class RecordedRoutes(ResponseModel):
    """GPS tracks of an exercise. Requires the ``routes`` feature."""

    route: RecordedRoute | None = None
    transition_route: RecordedRoute | None = None
    """Only set for multisport sessions."""


class SessionPhysicalInformation(ResponseModel):
    """The user's physical information at the time of the session."""

    modified: UtcDatetime | None = None
    created: UtcDatetime | None = None
    birthday: dt.date | None = None
    sex: Sex | None = None
    weight_kg: float | None = None
    height_cm: int | None = None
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
    typical_day: SessionTypicalDay | None = None
    met_threshold: float | None = None
    weekly_rt_sum: float | None = None
    functional_threshold_power: int | None = None
    """In watts."""

    speed_calibration_offset: float | None = None
    weight_source: SessionWeightSource | None = None
    sleep_goal_minutes: int | None = None
    maximum_aerobic_power: int | None = None
    """In watts."""

    maximum_aerobic_speed_kmh: float | None = None
    maximum_aerobic_speed_source: MaximumAerobicSpeedOrigin | None = None


class Zone(ResponseModel):
    """Limits of a zone and the time spent in it."""

    lower_limit: float | None = None
    higher_limit: float | None = None
    in_zone: int | None = None
    """Time spent in the zone, in milliseconds."""

    distance_meters: float | None = None
    muscle_load: float | None = None


class ExerciseZones(ResponseModel):
    """Time spent in each zone of one zone type."""

    type: ZoneType | None = None
    zones: Items[Zone] = Field(default_factory=list[Zone])


class ApplicationReference(ResponseModel):
    """Application that recorded the session."""

    name: str | None = None


class ProductReference(ResponseModel):
    """Product that recorded the session."""

    model_name: str | None = None


class TrainingSessionReference(ResponseModel):
    """Identifier of a training session."""

    id: ResourceId | None = None


class ExerciseReference(ResponseModel):
    """Identifier of an exercise."""

    id: ResourceId | None = None


class TrainingTargetReference(ResponseModel):
    """Training target the session was based on."""

    id: ResourceId | None = None


class FavoriteTargetReference(ResponseModel):
    """Favourite target the session was based on."""

    id: ResourceId | None = None


class CommentReference(ResponseModel):
    """Identifier of a comment."""

    id: ResourceId | None = None


class TrainingSessionComment(ResponseModel):
    """Comment written on a training session."""

    identifier: CommentReference | None = None
    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    note: str | None = None
    from_other_user: bool | None = None


class CalibrationOffset(ResponseModel):
    """Calibration offset applied to one sample source."""

    sample_source_type: SampleSourceType | None = None
    value: float | None = None


class CompletedSet(ResponseModel):
    """One set within a strength training round."""

    type: CompletedSetType | None = None
    start_time_delta_millis: int | None = None
    end_time_delta_millis: int | None = None
    resistance_type: ResistanceType | None = None
    movement: str | None = None
    avg_heart_rate: int | None = None
    """In beats per minute."""

    max_heart_rate: int | None = None
    """In beats per minute."""


class CompletedRound(ResponseModel):
    """One completed strength training round."""

    type: CompletedRoundType | None = None
    start_time_delta_millis: int | None = None
    end_time_delta_millis: int | None = None
    workout_phase: WorkoutPhase | None = None
    completed_sets: Items[CompletedSet] = Field(default_factory=list[CompletedSet])


class StrengthTrainingResults(ResponseModel):
    """Strength training results of an exercise."""

    completed_rounds: Items[CompletedRound] = Field(default_factory=list[CompletedRound])


class TestPhase(ResponseModel):
    """Summary of one phase of a performance test."""

    start_time: LocalDatetime | None = None
    end_time: LocalDatetime | None = None
    duration_millis: int | None = None
    avg_hr_bpm: int | None = None
    max_hr_bpm: int | None = None
    avg_speed_kmh: float | None = None
    max_speed_kmh: float | None = None
    avg_cadence: int | None = None
    """In rounds per minute."""

    max_cadence: int | None = None
    """In rounds per minute."""

    avg_power: int | None = None
    """In watts."""

    max_power: int | None = None
    """In watts."""


class CyclingTest(ResponseModel):
    """Result of a cycling performance test."""

    start_time: LocalDatetime | None = None
    end_time: LocalDatetime | None = None
    warmup: TestPhase | None = None
    performance: TestPhase | None = None
    cooldown: TestPhase | None = None
    fitness_class: CyclingFitnessClass | None = None
    functional_threshold_power: int | None = None
    """In watts."""

    previous_functional_threshold_power: int | None = None
    """In watts."""

    vo2max: int | None = Field(default=None, alias="vo2max")
    """In ml/kg/min."""


class RunningTest(ResponseModel):
    """Result of a running performance test."""

    start_time: LocalDatetime | None = None
    end_time: LocalDatetime | None = None
    warmup: TestPhase | None = None
    performance: TestPhase | None = None
    cooldown: TestPhase | None = None
    category: RunningTestCategory | None = None
    max_aerobic_speed_kmh: float | None = None
    max_aerobic_power: int | None = None
    """In watts."""

    max_hr_bpm: int | None = None
    vo2max: int | None = Field(default=None, alias="vo2max")
    """In ml/kg/min."""

    initial_speed_kmh: int | None = None
    speed_increase_rate: float | None = None
    quality_rate_percent: int | None = None


class WalkingTest(ResponseModel):
    """Result of a walking test."""

    start_time: LocalDatetime | None = None
    end_time: LocalDatetime | None = None
    warmup: TestPhase | None = None
    performance: TestPhase | None = None
    cooldown: TestPhase | None = None
    category: WalkingTestCategory | None = None
    fitness_class: WalkingFitnessClass | None = None
    avg_speed_kmh: float | None = None
    max_speed_kmh: float | None = None
    test_distance_meters: float | None = None
    steps: int | None = None
    avg_cadence: int | None = None
    """In rounds per minute."""

    max_cadence: int | None = None
    """In rounds per minute."""

    test_hr_bpm: int | None = None
    max_hr_bpm: int | None = None
    vo2max: int | None = Field(default=None, alias="vo2max")
    """In ml/kg/min."""

    walking_percent: int | None = None
    speed_variation_percent: int | None = None
    cadence_variation_percent: int | None = None
    hr_above65_pros_max_hr: int | None = None
    all_criterion_quality_percent: int | None = None
    steady_walking_guidance: int | None = None
    walking_speed_guidance: int | None = None
    duration: int | None = None


class SessionTestResults(ResponseModel):
    """Performance tests completed during a session."""

    cycling_test: CyclingTest | None = None
    running_test: RunningTest | None = None
    walking_test: WalkingTest | None = None


class Uphill(ResponseModel):
    """Uphill-specific details of a hill split."""

    uphill_number: int | None = None
    ascent_meters: float | None = None
    avg_incline_percent: float | None = None


class Downhill(ResponseModel):
    """Downhill-specific details of a hill split."""

    downhill_number: int | None = None
    descent_meters: float | None = None
    avg_decline_percent: float | None = None


class Hill(ResponseModel):
    """One detected hill."""

    type: HillType | None = None
    start_time: LocalDatetime | None = None
    end_time: LocalDatetime | None = None
    up_hill: Uphill | None = None
    down_hill: Downhill | None = None
    distance_meters: int | None = None
    max_speed_kmh: float | None = None
    avg_speed_kmh: float | None = None
    start_altitude_meters: float | None = None
    end_altitude_meters: float | None = None
    avg_hr_bpm: int | None = None
    max_hr_bpm: int | None = None
    duration: int | None = None
    avg_cadence: int | None = None
    """In rounds per minute."""

    max_cadence: int | None = None
    """In rounds per minute."""

    avg_power: int | None = None
    """In watts."""

    max_power: int | None = None
    """In watts."""


class HillSplits(ResponseModel):
    """Hills detected during a session."""

    start_time: LocalDatetime | None = None
    end_time: LocalDatetime | None = None
    total_uphill_distance_meters: int | None = None
    total_downhill_distance_meters: int | None = None
    total_uphill_count: int | None = None
    total_downhill_count: int | None = None
    hills: Items[Hill] = Field(default_factory=list[Hill])


class SampleSeries(ResponseModel):
    """Samples recorded at a fixed interval."""

    type: SampleType | None = None
    interval_millis: int | None = None
    values: Items[float] = Field(default_factory=list[float])
    """Unit depends on ``type``."""


class RRSample(ResponseModel):
    """One recorded beat-to-beat interval."""

    duration_millis: int | None = None
    offline: bool | None = None


class SwimmingPhase(ResponseModel):
    """One swimming phase."""

    start_offset_millis: int | None = None
    duration_millis: int | None = None
    style: SwimmingPhaseStyle | None = None
    strokes: int | None = None


class SwimmingPhases(ResponseModel):
    """Sequence of swimming phases."""

    start_time: LocalDatetime | None = None
    phases: Items[SwimmingPhase] = Field(default_factory=list[SwimmingPhase])


class ExerciseSamples(ResponseModel):
    """Samples of an exercise. Requires the ``samples`` feature."""

    samples: Items[SampleSeries] = Field(default_factory=list[SampleSeries])
    transition_samples: Items[SampleSeries] = Field(default_factory=list[SampleSeries])
    """Only set for multisport sessions."""

    rr_samples: Items[RRSample] = Field(default_factory=list[RRSample])
    transition_rr_samples: Items[RRSample] = Field(default_factory=list[RRSample])
    """Only set for multisport sessions."""

    swimming_phases: SwimmingPhases | None = None


class Statistics(ResponseModel):
    """Minimum, average and maximum of one measurement."""

    type: StatisticsType | None = None
    min: float | None = None
    """Unit depends on ``type``."""

    avg: float | None = None
    """Unit depends on ``type``."""

    max: float | None = None
    """Unit depends on ``type``."""


class TrainingPeaksStatistics(ResponseModel):
    """Power-based training statistics."""

    intensity_factor: float | None = None
    normalized_power: int | None = None
    """In watts."""

    training_stress_score: float | None = None


class SwimmingStyleStatistics(ResponseModel):
    """Statistics for one swimming style."""

    style: SwimmingStyle | None = None
    distance_meters: float | None = None
    stroke_count: int | None = None
    swimming_time_total_millis: int | None = None
    pool_time_min_millis: int | None = None
    hr_avg: int | None = None
    """In beats per minute."""

    hr_max: int | None = None
    """In beats per minute."""

    swolf_avg: float | None = None
    """In seconds."""


class SwimmingStatistics(ResponseModel):
    """Swimming statistics of an exercise."""

    distance_meters: float | None = None
    total_stroke_count: int | None = None
    pools_swum: int | None = None
    pool_units: PoolUnit | None = None
    pool_length: float | None = None
    """In metres."""

    swimming_styles: Items[SwimmingStyleStatistics] = Field(
        default_factory=list[SwimmingStyleStatistics]
    )


class ExerciseStatistics(ResponseModel):
    """Statistics of an exercise."""

    statistics: Items[Statistics] = Field(default_factory=list[Statistics])
    swimming_statistics: SwimmingStatistics | None = None
    training_peaks_statistics: TrainingPeaksStatistics | None = None


class LapSwimmingStatistics(ResponseModel):
    """Swimming statistics of a lap."""

    avg_secs_per_pool: float | None = None
    pools_swum: int | None = None
    strokes: int | None = None


class LapStatistics(ResponseModel):
    """Statistics of a lap."""

    statistics: Items[Statistics] = Field(default_factory=list[Statistics])
    swimming_statistics: LapSwimmingStatistics | None = None
    training_peaks_statistics: TrainingPeaksStatistics | None = None


class Lap(ResponseModel):
    """One lap."""

    split_time_millis: int | None = None
    duration_millis: int | None = None
    distance_meters: float | None = None
    start_location_latitude: float | None = None
    """In degrees."""

    start_location_longitude: float | None = None
    """In degrees."""

    start_location_altitude: float | None = None
    """In metres."""

    start_location_time_millis: int | None = None
    ascent_meters: float | None = None
    descent_meters: float | None = None
    statistics: LapStatistics | None = None


class Laps(ResponseModel):
    """Manual and automatic laps of an exercise."""

    laps: Items[Lap] = Field(default_factory=list[Lap])
    auto_laps: Items[Lap] = Field(default_factory=list[Lap])


class PauseTime(ResponseModel):
    """Interval during which recording was paused."""

    start_time: LocalDatetime | None = None
    end_time: LocalDatetime | None = None


class TrainingLoadReport(ResponseModel):
    """Cardio, muscle and perceived load."""

    cardio_load: float | None = None
    muscle_load: float | None = None
    cardio_load_interpretation: LoadInterpretation | None = None
    muscle_load_interpretation: LoadInterpretation | None = None
    calculation_time: UtcDatetime | None = None
    session_rpe: SessionRpe | None = None
    perceived_load: float | None = None
    perceived_load_interpretation: LoadInterpretation | None = None


class Exercise(ResponseModel):
    """One exercise of a session. Multisport sessions contain several."""

    identifier: ExerciseReference | None = None
    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    start_time: LocalDatetime | None = None
    stop_time: LocalDatetime | None = None
    duration_millis: int | None = None
    distance_meters: float | None = None
    calories: int | None = None
    """In kilocalories."""

    fat_percentage: int | None = None
    recovery_time_millis: int | None = None
    training_load: int | None = None
    carbo_percentage: int | None = None
    protein_percentage: int | None = None
    running_index: int | None = None
    latitude: float | None = None
    """In degrees."""

    longitude: float | None = None
    """In degrees."""

    ascent_meters: float | None = None
    descent_meters: float | None = None
    sprint_counter: int | None = None
    walking_duration_millis: int | None = None
    walking_distance_meters: float | None = None
    speed_calibration_offset: float | None = None
    timezone_offset_minutes: int | None = None
    calibration_offsets: Items[CalibrationOffset] = Field(default_factory=list[CalibrationOffset])
    sport: SportReference | None = None
    strength_training_results: StrengthTrainingResults | None = None
    training_load_report: TrainingLoadReport | None = None
    laps: Laps | None = None
    statistics: ExerciseStatistics | None = None
    zones: Items[ExerciseZones] = Field(default_factory=list[ExerciseZones])
    samples: ExerciseSamples | None = None
    routes: RecordedRoutes | None = None
    pause_times: Items[PauseTime] = Field(default_factory=list[PauseTime])


class TrainingSession(ResponseModel):
    """A recorded training session."""

    identifier: TrainingSessionReference | None = None
    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    start_time: LocalDatetime
    stop_time: LocalDatetime | None = None
    duration_millis: int | None = None
    name: str | None = None
    feeling: float | None = None
    """Feeling rated by the user, as a fraction."""

    device_id: str | None = None
    note: str | None = None
    latitude: float | None = None
    """In degrees."""

    longitude: float | None = None
    """In degrees."""

    distance_meters: float | None = None
    calories: int | None = None
    """In kilocalories."""

    training_load: int | None = None
    training_benefit: TrainingBenefit | None = None
    carbo_percentage: int | None = None
    fat_percentage: int | None = None
    protein_percentage: int | None = None
    recovery_time_millis: int | None = None
    hr_max: int | None = None
    """In beats per minute."""

    hr_avg: int | None = None
    """In beats per minute."""

    timezone_offset_minutes: int | None = None
    start_trigger: TrainingStartTrigger | None = None
    physical_information: SessionPhysicalInformation | None = None
    application: ApplicationReference | None = None
    sport: SportReference | None = None
    product: ProductReference | None = None
    training_target: TrainingTargetReference | None = None
    favorite_target: FavoriteTargetReference | None = None
    exercises: Items[Exercise] = Field(default_factory=list[Exercise])
    external_identifier: str | None = None
    """Identifier assigned by a third-party service."""

    test_results: SessionTestResults | None = None
    hill_splits: HillSplits | None = None
    training_load_report: TrainingLoadReport | None = None
    comments: Items[TrainingSessionComment] = Field(default_factory=list[TrainingSessionComment])


class TrainingSessionListResponse(Envelope):
    """Response of ``GET /training-sessions/list``."""

    wrapped_key = "trainingSessions"

    training_sessions: Items[TrainingSession] = Field(default_factory=list[TrainingSession])
