"""Protection of refreshed tokens from cancellation. Only used by the asynchronous client."""

from collections.abc import Awaitable, Callable
from typing import Final

import anyio
import anyio.lowlevel

from arcticlink.oauth import Token

SAVE_TIMEOUT: Final = 30.0
SAVE_ATTEMPTS: Final = 5


async def save_completely(save: Callable[[Token], Awaitable[None]], token: Token) -> None:
    """Save a token even if the caller is cancelled, and pass on the cancellation afterwards.

    Exceptions raised by ``save`` take precedence over the cancellation, so that a lost token does
    not go unnoticed.

    Raises:
        TimeoutError: If saving takes longer than ``SAVE_TIMEOUT`` seconds.
        RuntimeError: If saving was cancelled ``SAVE_ATTEMPTS`` times.

    """
    interruption: BaseException | None = None
    with anyio.move_on_after(SAVE_TIMEOUT, shield=True) as scope:
        for attempt in range(SAVE_ATTEMPTS):
            try:
                if attempt:
                    # The store may raise at once. Let the event loop enforce the time limit.
                    await anyio.lowlevel.checkpoint()
                await save(token)
                break
            except anyio.get_cancelled_exc_class() as exc:
                if scope.cancel_called:
                    raise
                # asyncio.Task.cancel() ignores the shield, but interrupts only once. Saving
                # replaces the stored token, so it can be repeated. The number of attempts is
                # limited, because the exception may also come from the store itself.
                interruption = exc
        else:
            raise RuntimeError(
                f"The token store was cancelled {SAVE_ATTEMPTS} times and did not save the token"
            ) from interruption
    if scope.cancelled_caught:
        raise TimeoutError(f"The token store did not save the token within {SAVE_TIMEOUT:g} s")
    if interruption is not None:
        raise interruption
    await anyio.lowlevel.checkpoint_if_cancelled()
