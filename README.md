# arcticlink

Typed Python SDK for the [Polar AccessLink Dynamic API **v4**](https://www.polar.com/polar-api-v4/).

> **Independent project.** This SDK is not an official Polar product and is not affiliated with,
> endorsed or supported by Polar Electro Oy. Polar and AccessLink are mentioned only to describe
> what the SDK works with.

- Asynchronous and synchronous clients with the same interface
- All [25 documented operations](https://github.com/solorisx/ArcticClient/blob/main/docs/coverage.md), with typed models for every JSON response
- OAuth 2.0 with automatic token refresh and pluggable token storage
- Automatic batching of date ranges that exceed the API's limits
- Structured exceptions, careful retries, no logging of secrets
- Three runtime dependencies: `httpx`, `pydantic` and `anyio`

The older API v3 is not supported.

**Status:** beta. The SDK has been checked against the live API with a test account. Where the API differs
from Polar's documentation, it follows the API. Some operations could not be verified for lack of
data, see [API coverage](https://github.com/solorisx/ArcticClient/blob/main/docs/coverage.md).

## Installation

Python 3.12 or newer is required. The package is not on PyPI yet, so install it from GitHub:

```shell
uv add "arcticlink @ git+https://github.com/solorisx/ArcticClient"
# or
pip install "arcticlink @ git+https://github.com/solorisx/ArcticClient"
```

## Quick start

```python
import datetime as dt

from arcticlink import AccessLinkClient

with AccessLinkClient("ACCESS_TOKEN", user_agent="MyApp/1.0") as client:
    sessions = client.training_sessions.list(dt.date(2026, 1, 1), dt.date(2026, 2, 1))
    for session in sessions:
        print(session.start_time, session.name, session.distance_meters)
```

`end` is always exclusive. The asynchronous client works the same way:

```python
import asyncio
import datetime as dt

from arcticlink import AsyncAccessLinkClient


async def main() -> None:
    async with AsyncAccessLinkClient("ACCESS_TOKEN", user_agent="MyApp/1.0") as client:
        sessions = await client.training_sessions.list(dt.date(2026, 1, 1), dt.date(2026, 2, 1))
        print(len(sessions))


asyncio.run(main())
```

It runs on asyncio and trio. The following examples use the synchronous client. For the
asynchronous one, prefix the class names with `Async` and use `await`, `async with` and `async for`.

`with` closes the connections of a client. Without it, call `close()`, or `aclose()` for the
asynchronous client, when you are done. In the examples below, `client` is an open client.

## Authentication

1. Create an API client at <https://admin.polaraccesslink.com> and register your redirect URL.
2. Send the user to the authorisation URL. Request a scope for each type of data you need, see
   [API coverage](https://github.com/solorisx/ArcticClient/blob/main/docs/coverage.md).
3. Exchange the code from the redirect for a token.

```python
from arcticlink import OAuthClient, Scope, generate_state, parse_authorization_response

with OAuthClient(CLIENT_ID, CLIENT_SECRET, redirect_uri=REDIRECT_URI) as oauth:
    # When the user starts the login:
    state = generate_state()  # keep it in the user's session
    url = oauth.authorization_url(
        [Scope.PROFILE_READ, Scope.TRAINING_SESSIONS_READ, Scope.SPORTS_READ], state=state
    )

    # When the user returns to the redirect URL:
    code = parse_authorization_response(request_url, expected_state=state)
    token = oauth.exchange_code(code)
```

`token` is a `Token` object. Pass its `access_token` to `AccessLinkClient`, or better a
`TokenManager`:

```python
from arcticlink import AccessLinkClient, InMemoryTokenStore, OAuthClient, TokenManager

store = InMemoryTokenStore(token)
with (
    OAuthClient(CLIENT_ID, CLIENT_SECRET) as oauth,
    AccessLinkClient(TokenManager(oauth, store)) as client,
):
    account = client.account.get()  # needs Scope.PROFILE_READ
```

Access tokens expire, currently after one hour. `TokenManager` refreshes them and saves the result.

To persist tokens, write a class with `load` and `save`. There is one store per user:

```python
from arcticlink import Token


class DatabaseTokenStore:
    def __init__(self, user_id: str) -> None:
        self.user_id = user_id

    def load(self) -> Token | None:
        text = database.read(self.user_id)
        return Token.model_validate_json(text) if text else None

    def save(self, token: Token) -> None:
        database.write(self.user_id, token.model_dump_json())
```

If several processes may refresh the same token at once, make sure only one of them does, for
example with a database lock. `TokenUnavailableError` means that the user has to authorise again.

## Training sessions

The API returns basic session data by default. Request *features* to get more:

```python
import datetime as dt

from arcticlink import TrainingSessionFeature as Feature
from arcticlink.models import SampleType

sessions = client.training_sessions.list(
    dt.date(2026, 1, 10),
    dt.date(2026, 1, 11),
    features=[Feature.SAMPLES, Feature.LAPS, Feature.ZONES],  # or TrainingSessionFeature for all
)
for session in sessions:
    for exercise in session.exercises:
        if exercise.samples:
            for series in exercise.samples.samples:
                if series.type is SampleType.HEART_RATE:
                    print(series.interval_millis, series.values)
```

With features, the API only accepts **one day per request**. The SDK splits longer ranges, so a
year costs 365 requests. For long ranges, use `iterate`, which yields sessions as they arrive:

```python
from arcticlink import TrainingSessionFeature as Feature

for session in client.training_sessions.iterate(start, end, features=[Feature.LAPS]):
    save(session)
```

Sport IDs are strings throughout the SDK. Resolve them with the catalogue:

```python
names = {sport.id.id: sport.name for sport in client.sports.list() if sport.id}
```

## GPS routes

```python
import datetime as dt

from arcticlink import TrainingSessionFeature as Feature

sessions = client.training_sessions.list(day, next_day, features=[Feature.ROUTES])
for session in sessions:
    for exercise in session.exercises:
        track = exercise.routes.route if exercise.routes else None
        if track and track.start_time:
            for point in track.way_points:
                time = track.start_time + dt.timedelta(milliseconds=point.elapsed_millis or 0)
                print(time, point.latitude, point.longitude, point.altitude)
```

Planned routes, which the user saved in Polar Flow, are a different resource:

```python
from arcticlink import PermissionDeniedError

for favorite in client.training_targets.favorites():
    for exercise in favorite.exercise:
        if exercise.route_id:
            try:
                route = client.routes.get(exercise.route_id)
            except PermissionDeniedError:
                pass  # Polar does not export routes from Komoot, Strava and others
```

## Errors and retries

| Exception | Meaning |
| --- | --- |
| `InvalidRequestError` | Invalid arguments; nothing was sent |
| `BadRequestError` | 400 |
| `AuthenticationError` | 401, even after a token refresh |
| `PermissionDeniedError` | 403: scope or user consent is missing |
| `NotFoundError` | 404 |
| `RateLimitError` | 429, with `retry_after` if the API sent it |
| `ServerError` | 5xx |
| `RequestTimeoutError`, `TransportError` | No response |
| `ResponseValidationError` | Unexpected response; the raw data is in `payload` |
| `OAuthError`, `StateMismatchError`, `TokenUnavailableError` | Authentication flow |

All of them derive from `AccessLinkError`. Those for a specific status of a data request (400 to 5xx)
also derive from `APIError`. The three exceptions of the authentication flow do not, although
`OAuthError` has a `status_code` if the token endpoint answered with an error.

Connection failures, timeouts and statuses 500, 502, 503 and 504 are retried twice with
exponential backoff and jitter. `Retry-After` is respected up to 60 seconds. Token requests are
never retried.

```python
from arcticlink import AccessLinkClient, RetryPolicy

retry = RetryPolicy(max_retries=4)
with AccessLinkClient(token.access_token, timeout=10, retry=retry) as client:
    sports = client.sports.list()
```

**Rate limits.** Polar allows 3,000 requests per 15 minutes and 100,000 per 24 hours for each
*client ID*, that is, for all of your users together. Rejected requests count towards the daily
limit. The SDK therefore retries a 429 only if the API says when to. It cannot see the requests of
other processes, so spread large imports yourself.

## Custom HTTP client

Pass an `httpx` client to share connections between users, use a proxy or mock the API in tests.
The SDK does not close it:

```python
import httpx

from arcticlink import AccessLinkClient

transport = httpx.MockTransport(lambda request: httpx.Response(200, json={"sports": []}))
with httpx.Client(transport=transport) as http_client:
    client = AccessLinkClient("token", http_client=http_client)
    assert client.sports.list() == []
```

## Compatibility with API changes

Unknown response fields are kept in `model_extra`. Unknown enum values are preserved and can be
recognised by `value.is_known`. Nearly every field can be `None`, because the API omits values, often
if they are zero or `false`. Responses with an unknown structure raise `ResponseValidationError`.

## Security and privacy

- Tokens grant access to health data. Encrypt them at rest and never commit them.
- The SDK stores nothing and logs only paths, status codes and delays. Tokens and text sent by the
  API are not part of `repr` or error messages. Response models *do* show their data in `repr`.
- Some exception attributes contain unfiltered data from outside, so take care when you log them:
  `APIError.api_message`, `OAuthError.error` and `.description`, and
  `ResponseValidationError.payload`.
- httpx itself logs request URLs, including dates, at level `INFO`.
- By using the API you accept [Polar's API agreement](https://www.polar.com/en/legal/polar-api-agreement).
  Among other things, it requires you to obtain the user's consent, publish a privacy policy, name
  Polar as the source of displayed data, and identify your application (see `user_agent`).

Please report vulnerabilities as described in [SECURITY.md](https://github.com/solorisx/ArcticClient/blob/main/SECURITY.md).

## Contributing

See [CONTRIBUTING.md](https://github.com/solorisx/ArcticClient/blob/main/CONTRIBUTING.md), the [design decisions](https://github.com/solorisx/ArcticClient/blob/main/docs/adr/index.md) and the
[changelog](https://github.com/solorisx/ArcticClient/blob/main/CHANGELOG.md).

## Licence

[MIT](https://github.com/solorisx/ArcticClient/blob/main/LICENSE). The licence covers this SDK only, not the API or the data obtained from it.
