"""
X-Request-ID middleware — every request gets a correlation id that shows
up in the response headers and in error payloads, so a user report like
"it failed" can be matched to the exact log lines.
"""
import re
import uuid
from contextvars import ContextVar

# Log formatters and error handlers read the current id from here
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

# Accept only safe correlation-id characters so a client header cannot forge
# multi-line log entries or emit invalid HTTP response headers.
_SAFE_RID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


class RequestIDMiddleware:
    """Pure ASGI correlation-ID middleware (no BaseHTTPMiddleware overhead)."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        incoming = ""
        for name, value in scope.get("headers") or ():
            if name.lower() == b"x-request-id":
                incoming = value.decode("latin-1", errors="ignore")
                break
        rid = incoming if _SAFE_RID.match(incoming) else uuid.uuid4().hex[:12]
        rid_bytes = rid.encode("ascii")
        token = request_id_var.set(rid)

        async def send_with_rid(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers") or [])
                if not any(k.lower() == b"x-request-id" for k, _ in headers):
                    headers.append((b"x-request-id", rid_bytes))
                message = {**message, "headers": headers}
            await send(message)

        try:
            await self.app(scope, receive, send_with_rid)
        finally:
            request_id_var.reset(token)
