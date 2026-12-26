"""Sports catalogue and sport profiles."""

from pydantic import Field

from arcticlink.models._base import (
    Envelope,
    Items,
    OpenEnum,
    ResourceId,
    ResponseModel,
    UtcDatetime,
)
from arcticlink.models.common import SportReference


class AerobicThresholdSource(OpenEnum):
    """Where an aerobic threshold value came from."""

    PHYSICAL_INFO = "AEROBIC_THRESHOLD_SOURCE_PHYSICAL_INFO"
    PROFILE = "AEROBIC_THRESHOLD_SOURCE_PROFILE"
    ESTIMATED = "AEROBIC_THRESHOLD_SOURCE_ESTIMATED"


class AnaerobicThresholdSource(OpenEnum):
    """Where an anaerobic threshold value came from."""

    PHYSICAL_INFO = "ANAEROBIC_THRESHOLD_SOURCE_PHYSICAL_INFO"
    PROFILE = "ANAEROBIC_THRESHOLD_SOURCE_PROFILE"
    ESTIMATED = "ANAEROBIC_THRESHOLD_SOURCE_ESTIMATED"


class AutoPauseTrigger(OpenEnum):
    """What triggers automatic pausing."""

    OFF = "AUTO_PAUSE_TRIGGER_OFF"
    TRIGGER_SPEED = "AUTO_PAUSE_TRIGGER_TRIGGER_SPEED"


class FunctionalThresholdPowerSource(OpenEnum):
    """Where a functional threshold power value came from."""

    PHYSICAL_INFO = "FTP_SOURCE_PHYSICAL_INFO"
    PROFILE = "FTP_SOURCE_PROFILE"
    ESTIMATED = "FTP_SOURCE_ESTIMATED"


class MaximumAerobicPowerSource(OpenEnum):
    """Where a maximum aerobic power value came from."""

    PHYSICAL_INFO = "MAP_SOURCE_PHYSICAL_INFO"
    PROFILE = "MAP_SOURCE_PROFILE"
    ESTIMATED = "MAP_SOURCE_ESTIMATED"


class MaximumAerobicSpeedSource(OpenEnum):
    """Where a maximum aerobic speed value came from."""

    PHYSICAL_INFO = "MAS_SOURCE_PHYSICAL_INFO"
    PROFILE = "MAS_SOURCE_PROFILE"
    ESTIMATED = "MAS_SOURCE_ESTIMATED"


class AltitudeSetting(OpenEnum):
    """Altitude recording setting."""

    OFF = "ALTITUDE_SETTING_OFF"
    ON = "ALTITUDE_SETTING_ON"


class HeartRateView(OpenEnum):
    """How heart rate is displayed."""

    BPM = "HEART_RATE_VIEW_BPM"
    PERCENTS_OF_HR_RESERVE = "HEART_RATE_VIEW_PERCENTS_OF_HR_RESERVE"
    PERCENTS_OF_MAX_HR = "HEART_RATE_VIEW_PERCENTS_OF_MAX_HR"


class HeartTouch(OpenEnum):
    """Action of the heart touch gesture."""

    OFF = "HEART_TOUCH_OFF"
    ACTIVATE_BACKLIGHT = "HEART_TOUCH_ACTIVATE_BACKLIGHT"
    SHOW_PREVIOUS_LAP = "HEART_TOUCH_SHOW_PREVIOUS_LAP"
    SHOW_TIME_OF_DAY = "HEART_TOUCH_SHOW_TIME_OF_DAY"


class TapButtonSensitivity(OpenEnum):
    """Tap sensitivity."""

    OFF = "SPORT_TAP_BUTTON_SENSITIVITY_OFF"
    VERY_LOW = "SPORT_TAP_BUTTON_SENSITIVITY_VERY_LOW"
    LOW = "SPORT_TAP_BUTTON_SENSITIVITY_LOW"
    MEDIUM = "SPORT_TAP_BUTTON_SENSITIVITY_MEDIUM"
    HIGH = "SPORT_TAP_BUTTON_SENSITIVITY_HIGH"


class TapButtonAction(OpenEnum):
    """Action of a tap."""

    OFF = "TAP_BUTTON_ACTION_OFF"
    TAKE_LAP = "TAP_BUTTON_ACTION_TAKE_LAP"
    CHANGE_TRAINING_VIEW = "TAP_BUTTON_ACTION_CHANGE_TRAINING_VIEW"
    ACTIVATE_BACKLIGHT = "TAP_BUTTON_ACTION_ACTIVATE_BACKLIGHT"


class MuscleLoadSetting(OpenEnum):
    """Muscle load setting."""

    OFF = "MUSCLE_LOAD_SETTING_OFF"
    ON = "MUSCLE_LOAD_SETTING_ON"


class PowerView(OpenEnum):
    """How power is displayed."""

    WATT = "POWER_VIEW_WATT"
    WATT_PER_KG = "POWER_VIEW_WATT_PER_KG"
    FTP_PERCENT = "POWER_VIEW_FTP_PERCENT"


class RemoteButtonAction(OpenEnum):
    """Action of a remote control button."""

    RING_BELL = "REMOTE_BUTTON_ACTION_RING_BELL"
    ACTIVATE_BACKLIGHT = "REMOTE_BUTTON_ACTION_ACTIVATE_BACKLIGHT"
    CHANGE_TRAINING_VIEW = "REMOTE_BUTTON_ACTION_CHANGE_TRAINING_VIEW"
    TAKE_LAP = "REMOTE_BUTTON_ACTION_TAKE_LAP"
    ACTIVATE_SAFETY_LIGHT = "REMOTE_BUTTON_ACTION_ACTIVATE_SAFETY_LIGHT"
    BROWSE_UP = "REMOTE_BUTTON_ACTION_BROWSE_UP"
    BROWSE_DOWN = "REMOTE_BUTTON_ACTION_BROWSE_DOWN"


class StrideSpeedSource(OpenEnum):
    """Preferred source of running speed."""

    STRIDE = "STRIDE_SPEED_SOURCE_STRIDE"
    GPS = "STRIDE_SPEED_SOURCE_GPS"


class SwimmingUnits(OpenEnum):
    """Swimming distance unit."""

    METERS = "SWIMMING_UNITS_METERS"
    YARDS = "SWIMMING_UNITS_YARDS"


class ZoneOptimizerSetting(OpenEnum):
    """Zone optimiser setting."""

    OFF = "ZONE_OPTIMIZER_SETTING_OFF"
    MODIFIED_OFF = "ZONE_OPTIMIZER_SETTING_MODIFIED_OFF"
    DEFAULT = "ZONE_OPTIMIZER_SETTING_DEFAULT"
    MODIFIED = "ZONE_OPTIMIZER_SETTING_MODIFIED"


class SportType(OpenEnum):
    """Structure of a sport."""

    SINGLE_SPORT = "SINGLE_SPORT"
    MULTI_SPORT = "MULTI_SPORT"
    SUB_SPORT = "SUB_SPORT"
    FREE_MULTI_SPORT = "FREE_MULTI_SPORT"


class SprintDetectionSource(OpenEnum):
    """Quantity used to detect sprints."""

    OFF = "SPRINT_DETECTION_SOURCE_OFF"
    SOURCE_ACCELERATION = "SPRINT_DETECTION_SOURCE_SOURCE_ACCELERATION"
    SOURCE_SPEED = "SPRINT_DETECTION_SOURCE_SOURCE_SPEED"


class RunningFactorSource(OpenEnum):
    """Where a running factor came from."""

    DEFAULT = "RUNNING_FACTOR_SOURCE_DEFAULT"
    AUTO_CALIBRATION = "RUNNING_FACTOR_SOURCE_AUTO_CALIBRATION"
    MANUAL_CALIBRATION = "RUNNING_FACTOR_SOURCE_MANUAL_CALIBRATION"


class StrideCalibrationType(OpenEnum):
    """How a stride sensor is calibrated."""

    MANUAL = "STRIDE_CALIB_TYPE_MANUAL"
    AUTO = "STRIDE_CALIB_TYPE_AUTO"


class SwimmingPoolUnits(OpenEnum):
    """Swimming pool length unit."""

    METERS = "SWIMMING_POOL_UNITS_METERS"
    YARDS = "SWIMMING_POOL_UNITS_YARDS"


class TrainingDisplayLayout(OpenEnum):
    """Layout of a training view."""

    UNSPECIFIED = "LAYOUT_UNSPECIFIED"
    DEFAULT = "LAYOUT_DEFAULT"
    FOUR_ITEM_SPECIAL_TOP = "LAYOUT_FOUR_ITEM_SPECIAL_TOP"
    SIX_ITEM_SPECIAL_RIGHT = "LAYOUT_SIX_ITEM_SPECIAL_RIGHT"
    SIX_ITEM_GRID = "LAYOUT_SIX_ITEM_GRID"
    EIGHT_ITEM_GRID = "LAYOUT_EIGHT_ITEM_GRID"


class TrainingReminderType(OpenEnum):
    """What triggers a training reminder."""

    OFF = "TRAINING_REMINDER_TYPE_OFF"
    CALORIES_BASED = "TRAINING_REMINDER_TYPE_CALORIES_BASED"
    DISTANCE_BASED = "TRAINING_REMINDER_TYPE_DISTANCE_BASED"
    TIME_BASED = "TRAINING_REMINDER_TYPE_TIME_BASED"


class HeartRateZoneSettingSource(OpenEnum):
    """Origin of the heart rate zone limits."""

    DEFAULT = "HEART_RATE_ZONE_SETTING_SOURCE_DEFAULT"
    THRESHOLD = "HEART_RATE_ZONE_SETTING_SOURCE_THRESHOLD"
    FREE = "HEART_RATE_ZONE_SETTING_SOURCE_FREE"


class PowerZoneCalculationMethod(OpenEnum):
    """How power zones are calculated."""

    UNKNOWN = "POWER_ZONE_CALCULATION_METHOD_UNKNOWN"
    FTP_BASED = "POWER_ZONE_CALCULATION_METHOD_FTP_BASED"
    MAP_BASED = "POWER_ZONE_CALCULATION_METHOD_MAP_BASED"


class PowerZoneSettingSource(OpenEnum):
    """Origin of the power zone limits."""

    DEFAULT = "POWER_ZONE_SETTING_SOURCE_DEFAULT"
    FREE = "POWER_ZONE_SETTING_SOURCE_FREE"


class SpeedZoneCalculationMethod(OpenEnum):
    """How speed zones are calculated."""

    UNKNOWN = "SPEED_ZONE_CALCULATION_METHOD_UNKNOWN"
    SPORT_SPECIFIC_PREDEFINED = "SPEED_ZONE_CALCULATION_METHOD_SPORT_SPECIFIC_PREDEFINED"
    MAS_BASED = "SPEED_ZONE_CALCULATION_METHOD_MAS_BASED"


class SpeedZoneSettingSource(OpenEnum):
    """Origin of the speed zone limits."""

    DEFAULT = "SPEED_ZONE_SETTING_SOURCE_DEFAULT"
    FREE = "SPEED_ZONE_SETTING_SOURCE_FREE"


class AutomaticLap(OpenEnum):
    """Automatic lap trigger."""

    OFF = "AUTOMATIC_LAP_OFF"
    DISTANCE = "AUTOMATIC_LAP_DISTANCE"
    DURATION = "AUTOMATIC_LAP_DURATION"
    LOCATION = "AUTOMATIC_LAP_LOCATION"


class GpsSetting(OpenEnum):
    """GPS recording setting."""

    OFF = "GPS_SETTING_OFF"
    ON_NORMAL = "GPS_SETTING_ON_NORMAL"
    ON_LONG = "GPS_SETTING_ON_LONG"
    ON_10_HZ = "GPS_SETTING_ON_10_HZ"
    ON_MEDIUM = "GPS_SETTING_ON_MEDIUM"


class SpeedView(OpenEnum):
    """Whether speed or pace is displayed."""

    PACE = "SPEED_VIEW_PACE"
    SPEED = "SPEED_VIEW_SPEED"


class AerobicThreshold(ResponseModel):
    """Aerobic heart rate threshold."""

    heart_rate_bpm: int | None = None
    source: AerobicThresholdSource | None = None


class AnaerobicThreshold(ResponseModel):
    """Anaerobic heart rate threshold."""

    heart_rate_bpm: int | None = None
    source: AnaerobicThresholdSource | None = None


class FunctionalThresholdPower(ResponseModel):
    """Functional threshold power."""

    power: int | None = None
    """In watts."""

    source: FunctionalThresholdPowerSource | None = None


class MaximumAerobicPower(ResponseModel):
    """Maximum aerobic power."""

    power: int | None = None
    """In watts."""

    source: MaximumAerobicPowerSource | None = None


class MaximumAerobicSpeed(ResponseModel):
    """Maximum aerobic speed."""

    speed: float | None = None
    """In km/h."""

    source: MaximumAerobicSpeedSource | None = None


class HeartRateZone(ResponseModel):
    """Limits of a heart rate zone."""

    lower_limit: int | None = None
    higher_limit: int | None = None


class SpeedZone(ResponseModel):
    """Limits of a speed zone."""

    lower_limit: float | None = None
    higher_limit: float | None = None


class PowerZone(ResponseModel):
    """Limits of a power zone."""

    lower_limit: int | None = None
    higher_limit: int | None = None


class SportZones(ResponseModel):
    """Zone limits configured for a sport."""

    heart_rate_zones: Items[HeartRateZone] = Field(default_factory=list[HeartRateZone])
    speed_zones: Items[SpeedZone] = Field(default_factory=list[SpeedZone])
    power_zones: Items[PowerZone] = Field(default_factory=list[PowerZone])
    heart_rate_setting_source: HeartRateZoneSettingSource | None = None
    power_setting_source: PowerZoneSettingSource | None = None
    speed_setting_source: SpeedZoneSettingSource | None = None
    power_zone_calculation_method: PowerZoneCalculationMethod | None = None
    speed_zone_calculation_method: SpeedZoneCalculationMethod | None = None


class TrainingDisplayItem(ResponseModel):
    """One item of a training view."""

    name: str | None = None
    id: int | None = None


class TrainingDisplay(ResponseModel):
    """One training view."""

    layout: TrainingDisplayLayout | None = None
    items: Items[TrainingDisplayItem] = Field(default_factory=list[TrainingDisplayItem])
    special_layout_items: Items[TrainingDisplayItem] = Field(
        default_factory=list[TrainingDisplayItem]
    )


class AlcorSiriusDisplaySettings(ResponseModel):
    """Display settings of Alcor and Sirius platform devices."""

    display: Items[TrainingDisplay] = Field(default_factory=list[TrainingDisplay])
    last_shown_display: int | None = None
    added_default_displays: int | None = None


class CapellaDisplaySettings(ResponseModel):
    """Display settings of Capella platform devices."""

    training_display: Items[TrainingDisplay] = Field(default_factory=list[TrainingDisplay])
    lap_display: Items[TrainingDisplay] = Field(default_factory=list[TrainingDisplay])


class AutoLapSettings(ResponseModel):
    """Automatic lap settings."""

    automatic_lap: AutomaticLap | None = None
    automatic_lap_distance: float | None = None
    automatic_lap_duration: int | None = None


class AutoPause(ResponseModel):
    """Automatic pause settings."""

    trigger: AutoPauseTrigger | None = None
    speed_threshold: float | None = None


class LocalizedName(ResponseModel):
    """Translated name of a sport."""

    long_name: str | None = None


class SportProfileProduct(ResponseModel):
    """Product that a set of settings applies to."""

    model_name: str | None = None


class SprintDetection(ResponseModel):
    """Sprint detection settings."""

    source: SprintDetectionSource | None = None
    sprint_threshold_acceleration: float | None = None
    sprint_threshold_speed: float | None = None
    """In km/h."""


class StrideSensorCalibration(ResponseModel):
    """Stride sensor calibration settings."""

    running_factor: float | None = None
    calib_type: StrideCalibrationType | None = None
    running_factor_source: RunningFactorSource | None = None


class SwimmingPoolInfo(ResponseModel):
    """Swimming pool settings."""

    swimming_pool_type: SwimmingPoolUnits | None = None
    pool_length: float | None = None


class TrainingReminder(ResponseModel):
    """Reminder shown during an exercise."""

    type: TrainingReminderType | None = None
    text: str | None = None
    calorie: int | None = None
    time: int | None = None
    distance: float | None = None


class Volume(ResponseModel):
    """Sound volume."""

    volume: int | None = None


class SupportedFeatures(ResponseModel):
    """Features that are relevant for a sport."""

    speed_zones: bool | None = None
    sensor_broadcasting_hr: bool | None = None
    power_zones_relevant: bool | None = None


class Sport(ResponseModel):
    """An entry of the sports catalogue."""

    id: SportReference | None = None
    modified: UtcDatetime | None = None
    name: str | None = None
    localized_names: dict[str, LocalizedName] = Field(default_factory=dict[str, LocalizedName])
    """Translated names keyed by language code."""

    parent_sport: SportReference | None = None
    type: SportType | None = None
    default_speed_view: SpeedView | None = None
    default_gps_setting: GpsSetting | None = None
    default_altitude_active: bool | None = None
    default_automatic_lap: AutomaticLap | None = None
    default_tap_active: bool | None = None
    supported_features: SupportedFeatures | None = None


class SportProfileProductSettings(ResponseModel):
    """Product-specific settings of a sport profile."""

    product: SportProfileProduct | None = None
    vibration: bool | None = None
    auto_scrolling: bool | None = None
    stride_sensor_calib_settings: StrideSensorCalibration | None = None
    swimming_pool: SwimmingPoolInfo | None = None
    altitude_setting: AltitudeSetting | None = None
    gps_setting: GpsSetting | None = None
    auto_pause: AutoPause | None = None
    autolap_settings: AutoLapSettings | None = None
    heart_rate_view: HeartRateView | None = None
    capella_display_settings: CapellaDisplaySettings | None = None
    alcor_sirius_display_settings: AlcorSiriusDisplaySettings | None = None
    tap_button_action: TapButtonAction | None = None
    sport_tap_button_sensitivity: TapButtonSensitivity | None = None
    voice_guidance: bool | None = None
    heart_touch: HeartTouch | None = None
    auto_start: bool | None = None


class SportProfileSettings(ResponseModel):
    """General settings of a sport profile."""

    sensor_broadcasting_hr: bool | None = None
    hr_zone_lock_available: bool | None = None
    speed_zone_lock_available: bool | None = None
    power_zone_lock_available: bool | None = None
    volume: Volume | None = None
    speed_view: SpeedView | None = None
    zone_optimizer_setting: ZoneOptimizerSetting | None = None
    zone_limits: SportZones | None = None
    training_reminder: TrainingReminder | None = None
    power_view: PowerView | None = None
    stride_speed_source: StrideSpeedSource | None = None
    swimming_units: SwimmingUnits | None = None
    muscle_load_setting: MuscleLoadSetting | None = None
    remote_button_actions: Items[RemoteButtonAction] = Field(
        default_factory=list[RemoteButtonAction]
    )


class SportProfile(ResponseModel):
    """Configuration of a sport."""

    sport_id: ResourceId | None = None
    settings: SportProfileSettings | None = None
    sport_factor: float | None = None
    aerobic_threshold: AerobicThreshold | None = None
    anaerobic_threshold: AnaerobicThreshold | None = None
    sprint_detection_settings: SprintDetection | None = None
    product_settings: Items[SportProfileProductSettings] = Field(
        default_factory=list[SportProfileProductSettings]
    )
    sub_profile_uuids: Items[str] = Field(default_factory=list[str])
    maximum_aerobic_speed: MaximumAerobicSpeed | None = None
    maximum_aerobic_power: MaximumAerobicPower | None = None
    functional_threshold_power: FunctionalThresholdPower | None = None


class UserSportProfile(ResponseModel):
    """A sport profile owned by the user."""

    uuid: str | None = None
    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    profile: SportProfile | None = None


class SportProfileList(ResponseModel):
    """Ordered list of sport profiles."""

    index: int | None = None
    sport_profile_uuids: Items[str] = Field(default_factory=list[str])


class SportProfileCatalog(ResponseModel):
    """The user's sport profile lists."""

    uuid: str | None = None
    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    active_sport_profile_list_index: int | None = None
    lists: Items[SportProfileList] = Field(default_factory=list[SportProfileList])


class SportProfilesResponse(Envelope):
    """Response of ``GET /sports/profiles``."""

    wrapped_key = "profiles"

    profiles: Items[UserSportProfile] = Field(default_factory=list[UserSportProfile])


class SportsResponse(Envelope):
    """Response of ``GET /sports/list``."""

    wrapped_key = "sports"

    sports: Items[Sport] = Field(default_factory=list[Sport])


class SportProfileCatalogResponse(Envelope):
    """Response of ``GET /sports/profile-list-catalog``."""

    wrapped_key = "catalog"
    content_is_object = True

    catalog: SportProfileCatalog | None = None
