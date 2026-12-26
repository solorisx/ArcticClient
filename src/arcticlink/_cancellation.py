"""Protection of refreshed tokens from cancellation. Only used by the asynchronous client."""

from collections.abc import Awaitable, Callable
from typing import Final

import anyio
import anyio.lowlevel

from arcticlink.oauth import Token

SAVE_TIMEOUT: Final = 30.0


async def save_completely(save: Callable[[Token], Awaitable[None]], token: Token) -> None:
    """Save a token even if the caller is cancelled, and pass on the cancellation afterwards.

    Exceptions raised by ``save`` take precedence over the cancellation, so that a lost token does
    not go unnoticed.

    Raises:
        TimeoutError: If saving takes longer than ``SAVE_TIMEOUT`` seconds.

    """
    interruption: BaseException | None = None
    with anyio.move_on_after(SAVE_TIMEOUT, shield=True) as scope:
        while True:
            try:
                await save(token)
                break
            except anyio.get_cancelled_exc_class() as exc:
                if scope.cancel_called:
                    raise
                # asyncio.Task.cancel() ignores the shield, but interrupts only once. Saving
                # replaces the stored token, so it can be repeated.
                interruption = exc
    if scope.cancelled_caught:
        raise TimeoutError(f"The token store did not save the token within {SAVE_TIMEOUT:g} s")
    if interruption is not None:
        raise interruption
    await anyio.lowlevel.checkpoint_if_cancelled()
