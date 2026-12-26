# 1. Asynchronous and synchronous clients

**Status:** accepted

## Context

Web applications need an asynchronous client. Scripts and research notebooks are easier with a
synchronous one. Maintaining both by hand doubles the code and lets them drift apart. Running the
asynchronous client in a hidden event loop breaks in notebooks and inside other event loops.

## Decision

The asynchronous code in `_async` is the only source. `scripts/generate_sync.py` derives `_sync`
from it with a short list of text replacements, and does the same for the tests. The results are
committed, so that type checkers, debuggers and installations from Git work without a build step.
Everything that performs no I/O exists only once.

`anyio` provides locks and sleeping. httpx already depends on it, and it adds support for trio.

## Consequences

- Both clients have the same interface and are tested equally.
- Contributors have to run the script. CI verifies that they did.
- Code in `_async` has to stay simple enough for textual replacement.
