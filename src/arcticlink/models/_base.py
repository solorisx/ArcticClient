"""Building blocks shared by all response models."""

import datetime as dt
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from typing import Annotated, ClassVar, Self, TypeVar, cast

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    model_validator,
)
from pydantic.alias_generators import to_camel

T = TypeVar("T")


class ResponseModel(BaseModel):
    """Base class of all response models.

    Fields are exposed in ``snake_case``. Fields the SDK does not know yet are kept and
    available through ``model_extra``. Instances are immutable.

    ``model_validate_json`` restores the output of ``model_dump_json``, with or without aliases.
    JSON has no numbers for NaN and infinity, so they are written as strings such as ``"NaN"``.
    """

    model_config = ConfigDict(
        alias_generator=to_camel,
        extra="allow",
        frozen=True,
        hide_input_in_errors=True,
        populate_by_name=True,
        protected_namespaces=(),
        ser_json_inf_nan="strings",
    )


def _require_known_field(model: ResponseModel) -> None:
    extra = model.model_extra or {}
    if extra and not model.model_fields_set - extra.keys():
        fields = type(model).model_fields.items()
        expected = ", ".join(f"'{info.alias or name}'" for name, info in fields)
        raise ValueError(f"none of the expected fields found, expected any of {expected}")


class TopLevelResponse(ResponseModel):
    """Object that is returned by an operation as a whole.

    An object without any known field is rejected, because it would otherwise look like an empty
    result.
    """

    @model_validator(mode="after")
    def _reject_unknown_structure(self) -> Self:
        _require_known_field(self)
        return self


class Envelope(TopLevelResponse):
    """Object that only wraps the actual content of a response.

    The API often omits wrappers that Polar documents, so both forms are accepted.
    """

    wrapped_key: ClassVar[str]
    """Documented JSON name of the field that holds the content."""
    alternative_keys: ClassVar[frozenset[str]] = frozenset()
    """Undocumented names under which the API sends the same content."""
    content_is_object: ClassVar[bool] = False
    """Whether the content is an object, whose fields may appear without the wrapper."""

    @model_validator(mode="before")
    @classmethod
    def _add_missing_wrapper(cls, value: object) -> object:
        if isinstance(value, list):
            return {cls.wrapped_key: cast("list[object]", value)}
        # Serialised models contain the field name instead of the key, unless aliases are used.
        if (
            not isinstance(value, dict)
            or not value
            or value.keys()
            & {
                cls.wrapped_key,
                *cls.model_fields,
            }
        ):
            return cast("object", value)
        content = cast("dict[str, object]", value)
        for key in cls.alternative_keys & content.keys():
            others = {name: item for name, item in content.items() if name != key}
            return {**others, cls.wrapped_key: content[key]}
        return {cls.wrapped_key: content} if cls.content_is_object else content

    @model_validator(mode="after")
    def _reject_unknown_content(self) -> Self:
        for name in type(self).model_fields:
            content = getattr(self, name)
            if isinstance(content, ResponseModel):
                _require_known_field(content)
        return self


class OpenEnum(StrEnum):
    """String enum that also accepts values added to the API after this release.

    An undocumented value becomes a member-like object that keeps the raw string, so it can be
    compared and serialised as usual. Use ``is_known`` to tell the two apart.
    """

    @classmethod
    def _missing_(cls, value: object) -> Self | None:
        if not isinstance(value, str):
            return None
        member = str.__new__(cls, value)
        member._name_ = value
        member._value_ = value
        return member

    @property
    def is_known(self) -> bool:
        """Whether this value is documented and part of the enum."""
        return self.value in type(self)._value2member_map_


def _assume_utc(value: dt.datetime) -> dt.datetime:
    return value.replace(tzinfo=dt.UTC) if value.tzinfo is None else value


def _id_to_str(value: object) -> object:
    return str(value) if isinstance(value, int) and not isinstance(value, bool) else value


def _none_to_empty(value: object) -> object:
    return [] if value is None else value


def _wrap_single(value: object) -> object:
    return [cast("object", value)] if isinstance(value, dict) else _none_to_empty(value)


def _parse_duration(value: object) -> object:
    # The API sends "300s". Pydantic writes and reads ISO 8601, for example "PT5M".
    if not isinstance(value, str) or value.startswith(("P", "-P")):
        return value
    try:
        if not value.endswith("s"):
            raise ValueError
        return dt.timedelta(microseconds=int(Decimal(value[:-1]) * 1_000_000))
    except (ValueError, OverflowError, InvalidOperation):
        raise ValueError("expected a duration in seconds such as '30s'") from None


UtcDatetime = Annotated[dt.datetime, AfterValidator(_assume_utc)]
"""Timestamp documented as UTC. Always timezone-aware, even if the API omits the offset."""

LocalDatetime = dt.datetime
"""Timestamp in the user's local time. Naive unless the API sends an offset."""

ProtoDuration = Annotated[dt.timedelta, BeforeValidator(_parse_duration)]
"""Duration sent as seconds with an ``s`` suffix, for example ``"28800s"``."""

ResourceId = Annotated[str, BeforeValidator(_id_to_str)]
"""Identifier. Always a string, since the API sends the same IDs as text and as numbers."""

Items = Annotated[list[T], BeforeValidator(_none_to_empty)]
"""List that is empty when the API omits it or sends ``null``."""

ItemOrItems = Annotated[list[T], BeforeValidator(_wrap_single)]
"""List that also accepts a single object."""
