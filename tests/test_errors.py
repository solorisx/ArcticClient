import datetime as dt
import pickle

from arcticlink import (
    AccessLinkError,
    OAuthError,
    RateLimitError,
    ResponseValidationError,
)


def test_errors_can_be_pickled() -> None:
    errors: list[AccessLinkError] = [
        RateLimitError(
            "limit", status_code=429, path="/sports/list", retry_after=dt.timedelta(seconds=5)
        ),
        OAuthError("denied", error="access_denied"),
        ResponseValidationError("invalid", payload={"a": 1}),
    ]
    for error in errors:
        copy = pickle.loads(pickle.dumps(error))  # noqa: S301
        assert type(copy) is type(error)
        assert str(copy) == str(error)
        assert vars(copy) == vars(error)
