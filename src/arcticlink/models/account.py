"""User account data."""

import datetime as dt
from dataclasses import dataclass, field
from enum import StrEnum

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
from arcticlink.models.common import (
    Sex,
    SportReference,
    TrainingBackground,
    TypicalDay,
    WeightSource,
)


class ConsentState(OpenEnum):
    """State of a consent."""

    UNSPECIFIED = "UNSPECIFIED"
    WITHDRAWN = "WITHDRAWN"
    ACCEPTED = "ACCEPTED"


class DateFormat(OpenEnum):
    """Preferred order of date components."""

    UNSPECIFIED = "DATE_FORMAT_UNSPECIFIED"
    DAY_MONTH_YEAR = "DATE_FORMAT_DAY_MONTH_YEAR"
    MONTH_DAY_YEAR = "DATE_FORMAT_MONTH_DAY_YEAR"
    YEAR_MONTH_DAY = "DATE_FORMAT_YEAR_MONTH_DAY"


class DateSeparator(OpenEnum):
    """Preferred date separator."""

    UNSPECIFIED = "DATE_SEPARATOR_UNSPECIFIED"
    PERIOD = "DATE_SEPARATOR_PERIOD"
    SLASH = "DATE_SEPARATOR_SLASH"
    HYPHEN = "DATE_SEPARATOR_HYPHEN"


class FirstDayOfWeek(OpenEnum):
    """Preferred first day of the week."""

    UNSPECIFIED = "FIRST_DAY_OF_WEEK_UNSPECIFIED"
    SUNDAY = "FIRST_DAY_OF_WEEK_SUNDAY"
    MONDAY = "FIRST_DAY_OF_WEEK_MONDAY"
    TUESDAY = "FIRST_DAY_OF_WEEK_TUESDAY"
    WEDNESDAY = "FIRST_DAY_OF_WEEK_WEDNESDAY"
    THURSDAY = "FIRST_DAY_OF_WEEK_THURSDAY"
    FRIDAY = "FIRST_DAY_OF_WEEK_FRIDAY"
    SATURDAY = "FIRST_DAY_OF_WEEK_SATURDAY"


class MeasurementUnit(OpenEnum):
    """Preferred measurement system."""

    UNSPECIFIED = "MEASUREMENT_UNIT_UNSPECIFIED"
    IMPERIAL = "MEASUREMENT_UNIT_IMPERIAL"
    METRIC = "MEASUREMENT_UNIT_METRIC"


class TimeFormat(OpenEnum):
    """Preferred clock format."""

    UNSPECIFIED = "TIME_FORMAT_UNSPECIFIED"
    TWENTY_FOUR_HOUR = "TIME_FORMAT_TWENTY_FOUR_HOUR"
    TWELVE_HOUR = "TIME_FORMAT_TWELVE_HOUR"


class TimeSeparator(OpenEnum):
    """Preferred time separator."""

    UNSPECIFIED = "TIME_SEPARATOR_UNSPECIFIED"
    COLON = "TIME_SEPARATOR_COLON"
    PERIOD = "TIME_SEPARATOR_PERIOD"


class Address(ResponseModel):
    """Postal address."""

    street1: str | None = None
    street2: str | None = None
    street3: str | None = None
    country_code: str | None = None
    state_code: str | None = None
    city: str | None = None
    zip_code: str | None = None


class BasicInfo(ResponseModel):
    """Name, email address and account timestamps."""

    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    nickname: str | None = None
    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None


class ConsentMetadata(ResponseModel):
    """Additional details of a consent."""

    description: str | None = None
    content: str | None = None


class Consent(ResponseModel):
    """Current state of one consent."""

    type: str | None = None
    version: str | None = None
    accepted: bool | None = None
    metadata: Items[ConsentMetadata] = Field(default_factory=list[ConsentMetadata])
    approved_data_types: Items[str] = Field(default_factory=list[str])
    unapproved_data_types: Items[str] = Field(default_factory=list[str])


class ConsentHistoryEntry(ResponseModel):
    """One entry of the consent history."""

    type: str | None = None
    version: str | None = None
    created: UtcDatetime | None = None
    state: ConsentState | None = None
    consent_metadata: Items[ConsentMetadata] = Field(default_factory=list[ConsentMetadata])


class ContactInformation(ResponseModel):
    """Phone number and postal address."""

    phone_number: str | None = None
    address: Address | None = None


class FollowedClub(ResponseModel):
    """Club followed by the user."""

    id: ResourceId | None = None
    name: str | None = None
    followed: UtcDatetime | None = None


class LocalizationSettings(ResponseModel):
    """Language, unit and formatting preferences."""

    first_day_of_week: FirstDayOfWeek | None = None
    measurement_unit: MeasurementUnit | None = None
    date_format: DateFormat | None = None
    date_separator: DateSeparator | None = None
    time_format: TimeFormat | None = None
    time_separator: TimeSeparator | None = None
    timezone_offset_minutes: int | None = None
    language: str | None = None
    flow_language: str | None = None


class ProfileInformation(ResponseModel):
    """Public profile details."""

    motto: str | None = None
    favorite_sports: Items[SportReference] = Field(default_factory=list[SportReference])


class AccountPhysicalInformation(ResponseModel):
    """The user's current physical information."""

    sex: Sex | None = None
    birthday: dt.date | None = None
    height: float | None = None
    """In centimetres."""

    weight: float | None = None
    """In kilograms."""

    weight_source: WeightSource | None = None
    training_background: TrainingBackground | None = None
    vo2_max: int | None = None
    """In ml/kg/min."""

    maximum_heart_rate: int | None = None
    """In beats per minute."""

    resting_heart_rate: int | None = None
    """In beats per minute."""

    aerobic_threshold: int | None = None
    """In beats per minute."""

    anaerobic_threshold: int | None = None
    """In beats per minute."""

    sleep_goal: int | None = None
    """In milliseconds."""

    typical_day: TypicalDay | None = None
    met_threshold: float | None = None
    weekly_recovery_time_sum: float | None = None
    """Unit is undocumented."""

    functional_threshold_power: int | None = None
    """In watts."""

    speed_calibration_offset: float | None = None
    """In km/h."""

    maximum_aerobic_power: int | None = None
    """In watts."""

    maximum_aerobic_speed: float | None = None
    """Documented by Polar as min/km, unlike the km/h used by other endpoints."""

    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    weight_last_modified: UtcDatetime | None = None
    training_background_last_modified: UtcDatetime | None = None
    vo2_max_last_modified: UtcDatetime | None = None
    sleep_goal_last_modified: UtcDatetime | None = None
    weekly_recovery_time_sum_last_modified: UtcDatetime | None = None
    functional_threshold_power_last_modified: UtcDatetime | None = None
    maximum_aerobic_power_last_modified: UtcDatetime | None = None
    maximum_aerobic_speed_last_modified: UtcDatetime | None = None


class UserSetting(ResponseModel):
    """General setting as a name/value pair."""

    name: str | None = None
    value: str | None = None


class TestPreferences(ResponseModel):
    """Preferences related to tests."""

    orthostatic_reset_date: LocalDatetime | None = None
    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None


class AccountData(ResponseModel):
    """All account data of the user."""

    basic_info: BasicInfo | None = None
    profile_information: ProfileInformation | None = None
    localization_settings: LocalizationSettings | None = None
    general_settings: Items[UserSetting] = Field(default_factory=list[UserSetting])
    physical_information: AccountPhysicalInformation | None = None
    contact_information: ContactInformation | None = None
    consents: Items[Consent] = Field(default_factory=list[Consent])
    user_test_preferences: TestPreferences | None = None
    consent_history_states: Items[ConsentHistoryEntry] = Field(
        default_factory=list[ConsentHistoryEntry]
    )
    followed_clubs: Items[FollowedClub] = Field(default_factory=list[FollowedClub])


class AccountDataResponse(Envelope):
    """Response of ``GET /user/account-data``."""

    wrapped_key = "accountData"
    content_is_object = True

    account_data: AccountData | None = None


class ProfilePictureSize(StrEnum):
    """Available sizes of a profile picture."""

    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


@dataclass(frozen=True, slots=True)
class ProfilePicture:
    """Image data of a profile picture."""

    content: bytes = field(repr=False)
    content_type: str | None
