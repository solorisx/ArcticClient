"""Date-range validation and batching."""

import datetime as dt
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from arcticlink.errors import InvalidRequestError


@dataclass(frozen=True, slots=True)
class RangeLimit:
    """Longest date range accepted by an operation, in days."""

    days: int
    days_with_features: int | None = None
    end_inclusive: bool = False
    """Whether the API, contrary to its documentation, includes the day passed as ``to``."""
    timestamps: bool = False
    """Whether the API expects timestamps instead of dates."""

    def max_days(self, *, has_features: bool) -> int:
        """Return the limit that applies to a request."""
        if has_features and self.days_with_features is not None:
            return self.days_with_features
        return self.days


def split_range(
    start: dt.date, end: dt.date, max_days: int | None
) -> Iterator[tuple[dt.date, dt.date]]:
    """Split ``[start, end)`` into consecutive windows of at most ``max_days`` days."""
    for value in (start, end):
        if isinstance(value, dt.datetime):
            raise InvalidRequestError("start and end must be dates, not datetimes")
    if start >= end:
        raise InvalidRequestError("end is exclusive and must be later than start")
    return _windows(start, end, max_days)


def _windows(
    start: dt.date, end: dt.date, max_days: int | None
) -> Iterator[tuple[dt.date, dt.date]]:
    while start < end:
        remaining = (end - start).days
        stop = start + dt.timedelta(days=min(remaining, max_days or remaining))
        yield start, stop
        start = stop


def window_params(
    limit: RangeLimit | None,
    start: dt.date,
    end: dt.date,
    features: Sequence[str] = (),
) -> Iterator[dict[str, str | list[str]]]:
    """Return the query parameters of each request needed to cover ``[start, end)``."""
    max_days = limit.max_days(has_features=bool(features)) if limit else None
    overlap = dt.timedelta(days=1 if limit and limit.end_inclusive else 0)
    suffix = "T00:00:00" if limit and limit.timestamps else ""
    for window_start, window_end in split_range(start, end, max_days):
        params: dict[str, str | list[str]] = {
            "from": window_start.isoformat() + suffix,
            "to": (window_end - overlap).isoformat() + suffix,
        }
        if features:
            params["features"] = list(features)
        yield params
