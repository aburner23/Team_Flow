"""Give every request an ID, and write one log line when it finishes."""

import re
import time
import uuid

import structlog
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = structlog.get_logger("app.request")

_VALID_REQUEST_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
# Invite links carry a secret token in the path. Secrets must not end up in logs.
_SECRET_IN_PATH = re.compile(r"(/invitations/)[^/]+(/accept)")


def redact_path(path: str) -> str:
    return _SECRET_IN_PATH.sub(r"\1[hidden]\2", path)


class RequestContextMiddleware:
    """A plain ASGI middleware, so it also works with streamed responses."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        incoming = dict(scope["headers"]).get(b"x-request-id", b"").decode("latin-1")
        # Only reuse the caller's ID if it looks harmless; otherwise make a new one.
        request_id = incoming if _VALID_REQUEST_ID.match(incoming) else uuid.uuid4().hex

        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)

        status_code = 500
        started = time.perf_counter()

        async def send_with_request_id(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                message["headers"] = [
                    *message.get("headers", []),
                    (b"x-request-id", request_id.encode()),
                ]
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            logger.info(
                "request",
                method=scope["method"],
                path=redact_path(scope["path"]),
                status=status_code,
                duration_ms=round((time.perf_counter() - started) * 1000, 1),
            )
