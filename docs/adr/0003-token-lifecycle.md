# 3. OAuth token lifecycle

**Status:** accepted

## Context

Access tokens are valid for one hour (12 hours according to the documentation) and are replaced with a refresh token. Polar does not document
whether the refresh token changes, or whether the old one stays valid.

## Decision

- `OAuthClient` performs the flow. Pure functions create and validate URLs and state.
- `TokenProvider` is the only interface the API client knows. `TokenManager` implements it on top of
  a `TokenStore`, a protocol with `load` and `save` for the token of one user.
- `TokenManager` refreshes five minutes before expiry, and once if the API answers 401. A lock
  prevents parallel refreshes. The store is read every time, so tokens refreshed by other processes
  are used.
- Every refreshed token is assumed to replace the old one and is saved immediately.
- Cancellation does not interrupt saving, as this would lose the only valid token. The asynchronous
  manager finishes saving under the lock, for at most 30 seconds, and is cancelled afterwards.
  Errors raised by `save` take precedence over the cancellation. asyncio can cancel a task despite a
  shielded cancel scope of anyio. In this case, `save` is repeated, which is safe because it replaces
  the token. After five cancelled attempts, `RuntimeError` is raised, as the store itself may be the
  one that is cancelled.
- Token requests are not retried, because the first attempt may have consumed the code or token.
- `state` is mandatory, although Polar treats it as optional, because omitting it allows CSRF.
- **Authlib is not used.** The flow consists of two form posts. Authlib would add dependencies,
  including `cryptography`, and its own HTTP session and token storage concepts, which conflict with
  injected HTTP clients and typed errors.

## Consequences

- Locking between processes is up to the store or application.
- If `save` fails after a refresh, the new token is lost and the user may have to authorise again.
- The same applies if a token request is cancelled or fails before its response has arrived.
