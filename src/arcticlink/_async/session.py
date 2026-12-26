"""Authenticated requests with retries."""

import logging

import anyio
import httpx

from arcticlink import _http
from arcticlink._async.auth import AsyncTokenProvider
from arcticlink._http import QueryParams, RetryPolicy
from arcticlink._operations import Operation
from arcticlink.models import ResponseModel

logger = logging.getLogger("arcticlink")


class AsyncSession:
    """Sends the requests of all resource groups."""

    def __init__(
        self,
        http_client: httpx.AsyncClient,
        auth: AsyncTokenProvider,
        *,
        base_url: str,
        retry: RetryPolicy,
        timeout: httpx.Timeout | None,
        user_agent: str,
    ) -> None:
        self._http_client = http_client
        self._auth = auth
        self._base_url = base_url.rstrip("/")
        self._retry = retry
        self._timeout = httpx.USE_CLIENT_DEFAULT if timeout is None else timeout
        self._user_agent = user_agent

    async def get[ModelT: ResponseModel](
        self,
        operation: Operation[ModelT],
        params: QueryParams | None = None,
        *,
        path: str | None = None,
    ) -> ModelT:
        """Perform an operation and parse the response."""
        response = await self.get_raw(operation, params, path=path)
        return _http.parse_model(response, operation.response_model, operation.path)

    async def get_raw(
        self,
        operation: Operation[ResponseModel | None],
        params: QueryParams | None = None,
        *,
        path: str | None = None,
        accept: str = "application/json",
    ) -> httpx.Response:
        """Perform an operation, retrying and refreshing the token as needed."""
        url = self._base_url + (path or operation.path)
        headers = {"Accept": accept, "User-Agent": self._user_agent}
        token = await self._auth.get_access_token() if operation.scope else None
        attempt = 0
        may_refresh = token is not None
        while True:
            if token is not None:
                headers["Authorization"] = _http.bearer(token)
            response: httpx.Response | None = None
            failure: httpx.RequestError | None = None
            try:
                response = await self._http_client.get(
                    url,
                    params=params,
                    headers=headers,
                    auth=None,
                    follow_redirects=False,
                    timeout=self._timeout,
                )
            except httpx.RequestError as exc:
                failure = exc
            if response is not None and response.is_success:
                return response
            if may_refresh and token and response is not None and response.status_code == 401:
                may_refresh = False
                replacement = await self._auth.refresh_access_token(token)
                if replacement is not None and replacement != token:
                    token = replacement
                    continue
            delay = self._retry.delay(attempt, response)
            if delay is None:
                if response is not None:
                    raise _http.api_error(response, operation.path)
                assert failure is not None  # noqa: S101
                raise _http.transport_error(failure, f"GET {operation.path}") from failure
            attempt += 1
            logger.debug(
                "Retrying GET %s in %.2f s (retry %d, %s)",
                operation.path,
                delay,
                attempt,
                response.status_code if response is not None else type(failure).__name__,
            )
            await anyio.sleep(delay)
