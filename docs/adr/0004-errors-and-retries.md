# 4. Errors and retries

**Status:** accepted

## Context

Polar enforces 3,000 requests per 15 minutes and 100,000 per 24 hours for each client ID. Requests
rejected by the short limit still count towards the long one. `Retry-After` is not documented.

## Decision

- All exceptions derive from `AccessLinkError`. httpx and pydantic exceptions are only visible as
  `__cause__`.
- Messages contain neither secrets nor user data, only the error message sent by the API. `ResponseValidationError.payload` holds the
  data for debugging, except for token responses.
- Data requests are `GET` and safe to repeat. They are retried twice after transport failures and
  500, 502, 503 or 504, with exponential backoff and full jitter.
- `Retry-After` takes precedence. If it exceeds 60 seconds, the error is raised, so that the
  application can schedule the work instead of blocking.
- A 429 without `Retry-After` is not retried, as this would only use up the daily quota.
- There is no client-side rate limiter. The quota is shared by all processes with the same client
  ID, which a limiter in one process cannot see. Batches are requested one after another.

## Consequences

Large imports have to handle `RateLimitError`. `iterate` yields results as they arrive, so that
progress can be saved.
