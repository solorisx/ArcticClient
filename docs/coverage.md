# API coverage

All 25 operations of the AccessLink Dynamic API v4, as documented in December 2026, are implemented.
Each one is tested with synthetic responses, using both the asynchronous and the synchronous client.

In December 2026 they were also checked against the live API with a test account, including login and
token refresh. Not everything could be verified, because the account did not contain all types of data:

- **No phases:** training targets work, but a favourite of type `PHASED` was returned with an empty list
  of phases. The structure of phases is therefore unverified.
- **Empty results only:** tests, sleep-wake vectors, subscriptions and all telemetry.
  Requests are accepted, but the structure of the entries is unverified.
- **Not found:** the sport profile catalogue. The API answers with 404, although the account has sport
  profiles, which `sports.profiles` returns.
- **Partly refused:** routes. A route imported into Polar Flow from a file works. Routes from third
  parties such as Komoot or Strava are answered with 403 (`PermissionDeniedError`).

| Operation | Method | Scope | Maximum range per request |
| --- | --- | --- | --- |
| `GET /training-sessions/list` | `training_sessions.list`, `.iterate` | `training_sessions:read` | 90 days; 1 day with features |
| `GET /training-target/calendar-targets` | `training_targets.list` | `training_targets:read` | not documented; 1,500 days accepted |
| `GET /training-target/favorites` | `training_targets.favorites` | `training_targets:read` | – |
| `GET /routes/{routeId}` | `routes.get` | `routes:read` | – |
| `GET /activity/list` | `activity.list`, `.iterate` | `activity:read` | 90 days; 1 day with features |
| `GET /calendar/list` | `calendar.list`, `.iterate` | `calendar:read` | 30 days (documented: 90) |
| `GET /tests/list` | `tests.list`, `.iterate` | `tests:read` | 90 days; 1 day with features |
| `GET /sleeps` | `sleep.list`, `.iterate` | `sleep:read` | 30 days; 1 day with features |
| `GET /sleep-wake-vectors` | `sleep.wake_vectors` | `sleep:read` | 7 days; only the last 90 days exist |
| `GET /nightly-recharge-results` | `nightly_recharge.list`, `.iterate` | `nightly_recharge:read` | 28 days; 1 day with features |
| `GET /continuous-samples` | `continuous_samples.heart_rate`, `.iterate_heart_rate` | `continuous_samples:read` | 30 days |
| `GET /ppi-samples` | `ppi.list`, `.iterate` | `ppi_data:read` | 90 days; 1 day with features |
| `GET /skin-contacts` | `skin_contact.list` | `skin_contact:read` | 90 days |
| `GET /temperature-measurements` | `temperature.list` | `temperature_measurement:read` | 90 days |
| `GET /user/account-data` | `account.get` | `profile:read` | – |
| `GET /user/profile-picture` | `account.profile_picture` | `profile:read` | – |
| `GET /user-devices` | `devices.get` | `devices:read` | – |
| `GET /sports/list` | `sports.list` | `sports:read` | – |
| `GET /sports/profiles` | `sports.profiles` | `sports:read` | – |
| `GET /sports/profile-list-catalog` | `sports.profile_catalog` | `sports:read` | – |
| `GET /subscriptions` | `subscriptions.list` | `user_subscription:read` | – |
| `GET /error-logs` | `telemetry.error_logs`, `.iterate_error_logs` | `telemetry:read` | paginated |
| `GET /mobile-telemetry-entries` | `telemetry.mobile_entries`, `.iterate_mobile_entries` | `telemetry:read` | paginated |
| `GET /telemetry-logs` | `telemetry.logs`, `.iterate_logs` | `telemetry:read` | paginated |
| `GET /hello` | `hello` | – | – |

OAuth 2.0: authorisation URL, authorisation code exchange and token refresh are implemented. Polar
documents neither PKCE nor token revocation for v4, so the SDK offers neither.

## Not offered by the API

- Retrieving a single training session by its ID. List the day on which it took place instead.
- Writing data. All v4 operations are read-only.
- Webhooks. They are part of v3 only.

## Differences between Polar's documentation and the API

Observed with the live API in December 2026:

| Documentation | API | Behaviour of the SDK |
| --- | --- | --- |
| Many fields are required. | Omits them, apparently whenever they are zero or `false`. | `None`. Only the date or start time of a record is required. |
| Account data, activity, calendar, tests, continuous samples, Nightly Recharge, subscriptions and routes are wrapped in an additional object. | No such object, except where only empty results (`{}` for tests) were seen. | Both forms are accepted. |
| Sports, sport profiles, favourites and training targets are wrapped in an object. | A plain list. | Both forms are accepted. |
| `temperatureMeasurementPeriod` | `temperatureMeasurementPeriods` | Both names are accepted. |
| `to` is exclusive. | Inclusive for `/activity/list` and `/continuous-samples`. | `end` is always exclusive. |
| `/calendar/list` accepts 90 days. | 30 days. | Batches of 30 days. |
| `/training-sessions/list` and `/calendar/list` accept dates. | Only timestamps. | Sends midnight. |
| `/training-target/calendar-targets` expects `fromDate` and `toDate`. | `from` and `to`. | Sends `from` and `to`. |
| Errors have an `errorMessage`. | Some have `error` instead. | Both are used. |
| Access tokens are valid for 12 hours. | One hour. | Uses the `expires_in` of the response. |
| It is not said whether a refresh returns a new refresh token. | It does. | Saves the new one, and keeps the old one if there is none. |
| `telemetry:read` is missing from the list of scopes. | Granted. | Included in `Scope`. |

Responses also contain the undocumented headers `RateLimit-Limit`, `RateLimit-Usage` and
`RateLimit-Reset`. The SDK does not use them yet.

## Other gaps and contradictions in Polar's documentation

The SDK handles these as follows. Please open an issue if the API behaves differently.

| Documentation | Behaviour of the SDK |
| --- | --- |
| The token endpoint is said to accept only `grant_type=authorization_code`, yet a refresh token flow is described. | Refreshes with `grant_type=refresh_token`, as defined by RFC 6749. |
| `Retry-After` is not mentioned. | Respected if sent. Without it, a 429 is raised immediately. |
| `default_sensor_broadcasting_hr` is marked as required but not defined. | Ignored. |
| `minDailyMetGoal`, `height` and `weight` of daily activity are integers with fractional examples. | Parsed as `float`. |
| `groups` of mobile telemetry is a single object. | Always a list; both forms are accepted. |
| Some timestamps described as UTC have no offset in the examples. | Treated as UTC. |
