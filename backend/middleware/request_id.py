"""
X-Request-ID middleware — every request gets a correlation id that shows
up in the response headers and in error payloads, so a user report like
"it failed" can be matched to the exact log lines.
"""
import re
import uuid
from contextvars import ContextVar

from starlette.middleware.base import BaseHTTPMiddleware

# Log formatters and error handlers read the current id from here
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

# Accept only safe correlation-id characters so a client header cannot forge
# multi-line log entries or emit invalid HTTP response headers.
_SAFE_RID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        incoming = request.headers.get("X-Request-ID", "")
        rid = incoming if _SAFE_RID.match(incoming) else uuid.uuid4().hex[:12]
        token = request_id_var.set(rid)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = rid
            return response
        finally:
            request_id_var.reset(token)
