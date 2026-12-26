"""Planned routes."""

from pydantic import Field

from arcticlink.models._base import (
    Envelope,
    Items,
    OpenEnum,
    ResourceId,
    ResponseModel,
    UtcDatetime,
)


class ForkDirection(OpenEnum):
    """Direction to take at a fork."""

    NO_DIRECTION = "NO_DIRECTION"
    LEFT = "LEFT"
    RIGHT = "RIGHT"


class RoundaboutOrientation(OpenEnum):
    """Driving direction in a roundabout."""

    UNKNOWN = "UNKNOWN"
    CLOCKWISE = "CLOCKWISE"
    COUNTERCLOCKWISE = "COUNTERCLOCKWISE"


class TurnDirection(OpenEnum):
    """Direction of a turn."""

    NO_DIRECTION = "NO_DIRECTION"
    LEFT = "LEFT"
    RIGHT = "RIGHT"


class TurnType(OpenEnum):
    """Sharpness of a turn."""

    REGULAR = "REGULAR"
    SLIGHT = "SLIGHT"
    SHARP = "SHARP"


class ContinueStraightInstruction(ResponseModel):
    """Continue straight. Carries no data; its presence is the instruction."""


class UTurnInstruction(ResponseModel):
    """Make a U-turn. Carries no data; its presence is the instruction."""


class ForkInstruction(ResponseModel):
    """Take a fork."""

    direction: ForkDirection | None = None


class TurnInstruction(ResponseModel):
    """Take a turn."""

    direction: TurnDirection | None = None
    type: TurnType | None = None


class RoundaboutExitInstruction(ResponseModel):
    """Leave a roundabout."""

    current_exit_number: int | None = None
    target_exit_number: int | None = None
    total_exits: int | None = None
    orientation: RoundaboutOrientation | None = None


class DirectionInstruction(ResponseModel):
    """One guidance instruction. Exactly one kind is expected to be set."""

    turn: TurnInstruction | None = None
    fork: ForkInstruction | None = None
    continue_straight: ContinueStraightInstruction | None = None
    u_turn: UTurnInstruction | None = None
    roundabout_exit: RoundaboutExitInstruction | None = None


class RouteLocation(ResponseModel):
    """Position of a route point."""

    longitude: float | None = None
    latitude: float | None = None
    altitude_meters: float | None = None


class RoutePoint(ResponseModel):
    """One point of a planned route."""

    location: RouteLocation | None = None
    distance_from_start_meters: float | None = None
    time_offset_from_start_millis: int | None = None
    instructions: Items[DirectionInstruction] = Field(default_factory=list[DirectionInstruction])


class Route(ResponseModel):
    """A planned route."""

    name: str | None = None
    distance_meters: float | None = None
    route_source: str | None = None
    source_id: str | None = None
    source_version_identifier: str | None = None
    route_points: Items[RoutePoint] = Field(default_factory=list[RoutePoint])
    has_instructions: bool | None = None
    sport_id: ResourceId | None = None


class UserRoute(ResponseModel):
    """A route saved by the user."""

    id: ResourceId | None = None
    route: Route | None = None
    created: UtcDatetime | None = None
    modified: UtcDatetime | None = None
    legacy_route_id: ResourceId | None = None


class RouteResponse(Envelope):
    """Response of ``GET /routes/{routeId}``."""

    wrapped_key = "userRoute"
    content_is_object = True

    user_route: UserRoute | None = None
