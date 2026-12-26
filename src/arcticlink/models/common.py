"""Types shared by several resource groups."""

from arcticlink.models._base import OpenEnum, ResourceId, ResponseModel


class Sex(OpenEnum):
    """Sex stored in the user's physical information."""

    UNSPECIFIED = "SEX_UNSPECIFIED"
    MALE = "SEX_MALE"
    FEMALE = "SEX_FEMALE"


class TrainingBackground(OpenEnum):
    """Self-reported amount of regular training."""

    UNSPECIFIED = "TRAINING_BACKGROUND_UNSPECIFIED"
    OCCASIONAL = "TRAINING_BACKGROUND_OCCASIONAL"
    REGULAR = "TRAINING_BACKGROUND_REGULAR"
    FREQUENT = "TRAINING_BACKGROUND_FREQUENT"
    HEAVY = "TRAINING_BACKGROUND_HEAVY"
    SEMI_PRO = "TRAINING_BACKGROUND_SEMI_PRO"
    PRO = "TRAINING_BACKGROUND_PRO"


class TypicalDay(OpenEnum):
    """Self-reported activity level of a typical day."""

    UNSPECIFIED = "TYPICAL_DAY_UNSPECIFIED"
    MOSTLY_SITTING = "TYPICAL_DAY_MOSTLY_SITTING"
    MOSTLY_STANDING = "TYPICAL_DAY_MOSTLY_STANDING"
    MOSTLY_MOVING = "TYPICAL_DAY_MOSTLY_MOVING"


class WeightSource(OpenEnum):
    """Where a weight value came from."""

    UNSPECIFIED = "WEIGHT_SOURCE_UNSPECIFIED"
    DEFAULT = "WEIGHT_SOURCE_DEFAULT"
    ESTIMATE = "WEIGHT_SOURCE_ESTIMATE"
    USER = "WEIGHT_SOURCE_USER"
    MEASURED = "WEIGHT_SOURCE_MEASURED"
    KEEP = "WEIGHT_SOURCE_KEEP"


class SportReference(ResponseModel):
    """Reference to an entry in the sports catalogue."""

    id: ResourceId | None = None


class DeviceReference(ResponseModel):
    """Reference to a device by UUID."""

    uuid: str | None = None


class DeviceIdReference(ResponseModel):
    """Reference to a device by its Polar device ID."""

    device_id: str | None = None
