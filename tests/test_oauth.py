import datetime as dt

import pytest

from arcticlink import (
    InvalidRequestError,
    OAuthError,
    RetryPolicy,
    StateMismatchError,
    Token,
    build_authorization_url,
    generate_state,
    parse_authorization_response,
)


def test_state_is_random() -> None:
    assert generate_state() != generate_state()
    assert len(generate_state()) >= 43


def test_url_without_redirect_uri() -> None:
    url = build_authorization_url("id", ["a", "a", "b"], state="s")
    assert url == (
        "https://auth.polar.com/oauth/authorize?client_id=id&response_type=code&scope=a+b&state=s"
    )


@pytest.mark.parametrize(("scopes", "state"), [([], "s"), ("sports:read", "s"), (["a"], "")])
def test_invalid_url_arguments(scopes: list[str] | str, state: str) -> None:
    with pytest.raises(InvalidRequestError):
        build_authorization_url("id", scopes, state=state)


def test_parse_authorization_response() -> None:
    url = "https://app.test/cb?product=1&state=abc&code=the-code"
    assert parse_authorization_response(url, expected_state="abc") == "the-code"


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("/cb?code=c", "abc"),
        ("/cb?code=c&state=xyz", "abc"),
        ("/cb?code=c&state=%C3%BC", "abc"),
        ("/cb?error=access_denied&state=xyz", "abc"),
        ("/cb?code=c&state=", ""),
        ("/cb?code=c", ""),
    ],
)
def test_state_mismatch(url: str, expected: str) -> None:
    with pytest.raises(StateMismatchError):
        parse_authorization_response(url, expected_state=expected)


def test_denied_authorization() -> None:
    with pytest.raises(OAuthError, match="access_denied") as caught:
        parse_authorization_response("/cb?error=access_denied&state=abc", expected_state="abc")
    assert caught.value.error == "access_denied"
    assert caught.value.status_code is None


def test_unknown_callback_error_is_not_part_of_the_message() -> None:
    url = "/cb?error=private&error_description=private&state=abc"
    with pytest.raises(OAuthError) as caught:
        parse_authorization_response(url, expected_state="abc")
    assert caught.value.error == caught.value.description == "private"
    assert "private" not in repr(caught.value)


def test_missing_code() -> None:
    with pytest.raises(InvalidRequestError):
        parse_authorization_response("/cb?state=abc", expected_state="abc")


def test_token_round_trip_and_repr() -> None:
    token = Token.from_response(
        {"access_token": "private-a", "refresh_token": "private-r", "expires_in": 10, "scope": "x"}
    )
    assert "private" not in repr(token)
    assert "private" not in str(token)
    assert Token.model_validate_json(token.model_dump_json()) == token


def test_token_expiry() -> None:
    token = Token(access_token="a", expires_at=dt.datetime.now(dt.UTC) + dt.timedelta(seconds=30))
    assert not token.is_expired()
    assert token.is_expired(leeway=dt.timedelta(minutes=1))
    assert token.scopes == frozenset()


def test_retry_backoff_is_bounded() -> None:
    policy = RetryPolicy(max_retries=10_000, backoff_base=1, backoff_max=4)
    for attempt, ceiling in ((0, 1), (1, 2), (2, 4), (9_999, 4)):
        for _ in range(20):
            delay = policy.delay(attempt, None)
            assert delay is not None
            assert 0 <= delay <= ceiling
    assert policy.delay(10_000, None) is None


def test_invalid_retry_policy() -> None:
    with pytest.raises(InvalidRequestError):
        RetryPolicy(max_retries=-1)
