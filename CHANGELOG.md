# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
follows [Semantic Versioning](https://semver.org/) as described in
[ADR 5](https://github.com/solorisx/arcticlink/blob/main/docs/adr/0005-versioning.md).

## [Unreleased]

## [0.1.0] - 2026-12-26

### Added

- Asynchronous and synchronous clients for all 25 operations of the AccessLink Dynamic API v4.
- OAuth 2.0 authorisation code flow, token refresh and token storage interface.
- Automatic batching of date ranges.
- Structured exceptions and configurable retries.
- Support for the differences between Polar's documentation and the live API, as listed in
  [API coverage](https://github.com/solorisx/arcticlink/blob/main/docs/coverage.md).

### Fixed

- A refreshed token is saved even if the task is cancelled in the meantime. Saving may take up to 30
  seconds; after that, `TimeoutError` is raised. If saving is cancelled five times, `RuntimeError` is
  raised.
- `Token` treats an `expires_at` without a time zone as UTC, and rejects token types other than
  bearer.
- The `iterate_…` methods of telemetry raise `ResponseValidationError` when page tokens form a cycle.
- Account data, devices, routes, the sport profile catalogue and telemetry pages with an unknown
  structure raise `ResponseValidationError` instead of looking empty.
- `model_validate_json` restores the output of `model_dump_json` for all responses. NaN and infinite
  values are written as strings such as `"NaN"` instead of `null`.
- The examples in the README are complete, close their HTTP clients and are tested.
- The reference lists all model fields, scopes, features and other enum members.

### Security

- Exception messages no longer repeat text sent by the API or the authorisation server, which may
  contain personal data. It is still available as `api_message`, `error` and `description`.
- An access token with characters that do not fit into a header, such as a trailing line break, raises
  `InvalidRequestError` instead of an exception that contains the token.
- `parse_authorization_response` rejects redirects with repeated or conflicting parameters.

[Unreleased]: https://github.com/solorisx/arcticlink/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/solorisx/arcticlink/releases/tag/v0.1.0
