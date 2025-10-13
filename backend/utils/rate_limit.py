from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from time import time
from typing import Dict, Tuple


class SimpleRateLimiter(BaseHTTPMiddleware):
    """Very simple in-memory rate limiter per IP+path.
    Not production-grade (single-process only), but good for basic protection.
    window_seconds: sliding window size
    max_requests: allowed requests within the window per key
    """

    def __init__(self, app, window_seconds: int = 10, max_requests: int = 50):
        super().__init__(app)
        self.window_seconds = window_seconds
        self.max_requests = max_requests
        self._buckets: Dict[Tuple[str, str], list] = {}

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        path = request.url.path
        key = (client_ip, path)

        now = time()
        window_start = now - self.window_seconds

        bucket = self._buckets.get(key, [])
        # Drop old timestamps
        bucket = [ts for ts in bucket if ts >= window_start]

        if len(bucket) >= self.max_requests:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Too Many Requests",
                    "retry_after_seconds": int(self.window_seconds / 2),
                },
            )

        bucket.append(now)
        self._buckets[key] = bucket
        return await call_next(request)

















