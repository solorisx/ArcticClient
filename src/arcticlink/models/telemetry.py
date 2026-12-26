"""Device and mobile application telemetry."""

from pydantic import Field

from arcticlink.models._base import (
    ItemOrItems,
    Items,
    LocalDatetime,
    OpenEnum,
    ResponseModel,
    TopLevelResponse,
    UtcDatetime,
)


class CrashType(OpenEnum):
    """Kind of device crash."""

    OTHER = "CRASH_OTHER"
    HARDFAULT = "CRASH_HARDFAULT"
    CONTRACT_VIOLATION = "CRASH_CONTRACT_VIOLATION"
    TEST = "CRASH_TEST"


class DeviceState(OpenEnum):
    """What the device was doing."""

    OTHER = "STATE_OTHER"
    EXERCISE = "STATE_EXERCISE"
    IDLE = "STATE_IDLE"


class ErrorLog(ResponseModel):
    """One device error log entry."""

    timestamp: LocalDatetime | None = None
    product_name: str | None = None
    firmware_version: str | None = None
    battery_level: float | None = None
    device_uptime_sec: float | None = None
    device_state: DeviceState | None = None
    crash_type: CrashType | None = None


class MobileTelemetryData(ResponseModel):
    """Key/value detail of a mobile telemetry entry."""

    key: str | None = None
    value: str | None = None


class MobileTelemetryEntry(ResponseModel):
    """One mobile telemetry entry."""

    type: str | None = None
    start_date_time: UtcDatetime | None = None
    end_date_time: UtcDatetime | None = None
    data: Items[MobileTelemetryData] = Field(default_factory=list[MobileTelemetryData])


class MobileTelemetryGroup(ResponseModel):
    """Telemetry entries sharing the same app, phone and device."""

    mobile_application_name: str | None = None
    mobile_application_version: str | None = None
    device_model_name: str | None = None
    device_firmware_version: str | None = None
    hashed_device_id: str | None = None
    phone_os_version: str | None = None
    phone_model: str | None = None
    phone_manufacturer: str | None = None
    entries: Items[MobileTelemetryEntry] = Field(default_factory=list[MobileTelemetryEntry])


class TelemetryEvent(ResponseModel):
    """One event of a telemetry log."""

    time_offset_s: float | None = None
    """In seconds."""

    event_description: str | None = None


class TelemetryLog(ResponseModel):
    """A device telemetry log."""

    events: Items[TelemetryEvent] = Field(default_factory=list[TelemetryEvent])


class ErrorLogsPage(TopLevelResponse):
    """One page of ``GET /error-logs``."""

    error_logs: Items[ErrorLog] = Field(default_factory=list[ErrorLog])
    next_page_token: str | None = None


class MobileTelemetryPage(TopLevelResponse):
    """One page of ``GET /mobile-telemetry-entries``."""

    groups: ItemOrItems[MobileTelemetryGroup] = Field(default_factory=list[MobileTelemetryGroup])
    """Documented as a single object; normalised to a list."""

    next_page_token: str | None = None


class TelemetryLogsPage(TopLevelResponse):
    """One page of ``GET /telemetry-logs``."""

    telemetry_logs: Items[TelemetryLog] = Field(default_factory=list[TelemetryLog])
    next_page_token: str | None = None
