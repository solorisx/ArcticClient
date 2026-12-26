"""User devices."""

from pydantic import Field

from arcticlink.models._base import Items, OpenEnum, ResponseModel, TopLevelResponse, UtcDatetime
from arcticlink.models.common import DeviceReference


class DeviceRegistrationEventType(OpenEnum):
    """Kind of registration event."""

    UNSPECIFIED = "EVENT_TYPE_UNSPECIFIED"
    ADDED = "EVENT_TYPE_ADDED"
    DELETED = "EVENT_TYPE_DELETED"


class ProductVariant(ResponseModel):
    """Product type and colour of a device."""

    product_description: str | None = None
    product_color: str | None = None


class Device(ResponseModel):
    """A device known to the user's account."""

    device_reference: DeviceReference | None = None
    firmware_version: str | None = None
    hardware_identifier: str | None = None
    sales_region: str | None = None
    product_variant: ProductVariant | None = None


class DeviceSetting(ResponseModel):
    """Device setting as a name/value pair."""

    name: str | None = None
    value: str | None = None


class ActiveDevice(ResponseModel):
    """A device currently registered to the user."""

    device_reference: DeviceReference | None = None
    registered: UtcDatetime | None = None
    device_settings: Items[DeviceSetting] = Field(default_factory=list[DeviceSetting])


class ArchivedDevice(ResponseModel):
    """A device that was deregistered."""

    device_reference: DeviceReference | None = None
    deregistered: UtcDatetime | None = None


class DeviceRegistrationEvent(ResponseModel):
    """Registration or deregistration of a device."""

    event_timestamp: UtcDatetime | None = None
    device_reference: DeviceReference | None = None
    event_type: DeviceRegistrationEventType | None = None


class UserDevicesData(ResponseModel):
    """Registration state and history of the user's devices."""

    active_devices: Items[ActiveDevice] = Field(default_factory=list[ActiveDevice])
    archived_devices: Items[ArchivedDevice] = Field(default_factory=list[ArchivedDevice])
    device_registration_events: Items[DeviceRegistrationEvent] = Field(
        default_factory=list[DeviceRegistrationEvent]
    )


class UserDevices(TopLevelResponse):
    """The user's devices. Response of ``GET /user-devices``."""

    devices_data: Items[Device] = Field(default_factory=list[Device])
    user_devices_data: UserDevicesData | None = None
