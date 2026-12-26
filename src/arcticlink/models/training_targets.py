"""Training targets and favourites."""

import datetime as dt

from pydantic import Field

from arcticlink.models._base import Envelope, Items, OpenEnum, ResourceId, ResponseModel


class ExerciseTargetType(OpenEnum):
    """Kind of exercise target."""

    FREE = "FREE"
    VOLUME = "VOLUME"
    PHASED = "PHASED"
    STEADY_RACE_PACE = "STEADY_RACE_PACE"
    ROUTE = "ROUTE"
    SEGMENT = "SEGMENT"
    STRENGTH = "STRENGTH"


class PhaseGoalType(OpenEnum):
    """What completes a phase."""

    MANUAL = "MANUAL"
    DURATION = "DURATION"
    DISTANCE = "DISTANCE"


class PhaseIntensityType(OpenEnum):
    """Quantity used to guide the intensity of a phase."""

    NONE = "NONE"
    HEART_RATE_ZONES = "HEART_RATE_ZONES"
    POWER_ZONES = "POWER_ZONES"
    SPEED_ZONES = "SPEED_ZONES"


class PhaseChangeType(OpenEnum):
    """How the device moves on to the next phase."""

    MANUAL = "MANUAL"
    AUTOMATIC = "AUTOMATIC"


class TargetDateTime(ResponseModel):
    """Date and time split into components, as used by training targets."""

    year: int | None = None
    month: int | None = None
    day: int | None = None
    hour: int | None = None
    min: int | None = None
    sec: int | None = None

    def to_datetime(self) -> dt.datetime:
        """Combine the components into a naive datetime.

        Components omitted by the API count as zero.

        Raises:
            ValueError: If the components do not form a valid date.

        """
        return dt.datetime(
            self.year or 0,
            self.month or 0,
            self.day or 0,
            self.hour or 0,
            self.min or 0,
            self.sec or 0,
        )


class PhaseGoal(ResponseModel):
    """Goal that completes a phase."""

    type: PhaseGoalType | None = None
    duration: int | None = None
    """In milliseconds."""

    distance: float | None = None
    """In metres."""


class PhaseIntensity(ResponseModel):
    """Zone range to stay in during a phase."""

    type: PhaseIntensityType | None = None
    lower_zone: int | None = None
    upper_zone: int | None = None


class PhaseOrRepeat(ResponseModel):
    """A phase, or a repeated block of child phases."""

    name: str | None = None
    """Set for phases."""

    change_type: PhaseChangeType | None = None
    goal: PhaseGoal | None = None
    """Set for phases."""

    intensity: PhaseIntensity | None = None
    repeat_count: int | None = None
    """Set for repeats."""

    phase_or_repeat: "Items[PhaseOrRepeat]" = Field(default_factory=lambda: list[PhaseOrRepeat]())


class ExerciseTarget(ResponseModel):
    """Target for a single exercise."""

    idx: int | None = None
    type: ExerciseTargetType | None = None
    duration: int | None = None
    """In milliseconds."""

    distance: float | None = None
    kilo_calories: int | None = None
    sport_id: ResourceId | None = None
    route_id: ResourceId | None = None
    segment_id: ResourceId | None = None
    phase_or_repeat: "Items[PhaseOrRepeat]" = Field(default_factory=lambda: list[PhaseOrRepeat]())


class TargetGuidance(ResponseModel):
    """Serialised guidance attached to a target."""

    data_serialization_type: int | None = None
    data: str | None = None


class TrainingSessionTarget(ResponseModel):
    """Session-level part of a training target."""

    id: ResourceId | None = None
    created: TargetDateTime | None = None
    modified: TargetDateTime | None = None
    name: str | None = None
    sport_id: ResourceId | None = None
    description: str | None = None
    start_time: TargetDateTime | None = None
    done: bool | None = None
    favorite_id: ResourceId | None = None
    program_id: ResourceId | None = None
    event_id: ResourceId | None = None
    on_demand_type_id: int | None = None
    program_uuid: str | None = None
    program_target_uuid: str | None = None
    program_source_type: str | None = None
    guidance: Items[TargetGuidance] = Field(default_factory=list[TargetGuidance])
    version: int | None = None
    non_user_editable: bool | None = None


class TrainingTarget(ResponseModel):
    """A planned training session."""

    session: TrainingSessionTarget | None = None
    exercise: Items[ExerciseTarget] = Field(default_factory=list[ExerciseTarget])


class FavoriteDetails(ResponseModel):
    """Descriptive part of a favourite."""

    id: ResourceId | None = None
    created: TargetDateTime | None = None
    modified: TargetDateTime | None = None
    name: str | None = None
    description: str | None = None
    organisation_id: ResourceId | None = None


class FavoriteTarget(ResponseModel):
    """A training target saved as a favourite."""

    favorite: FavoriteDetails | None = None
    exercise: Items[ExerciseTarget] = Field(default_factory=list[ExerciseTarget])


class FavoriteTargetsResponse(Envelope):
    """Response of ``GET /training-target/favorites``."""

    wrapped_key = "favoriteTarget"

    favorite_target: Items[FavoriteTarget] = Field(default_factory=list[FavoriteTarget])


class TrainingTargetsResponse(Envelope):
    """Response of ``GET /training-target/calendar-targets``."""

    wrapped_key = "trainingTarget"

    training_target: Items[TrainingTarget] = Field(default_factory=list[TrainingTarget])
