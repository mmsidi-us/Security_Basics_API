import time
from collections import defaultdict, deque
from typing import Deque, Dict

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.routers import items

# Explicit allow-list of frontend origins (never "*" in hardened production/dev configs)
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# Only the HTTP methods this API actually exposes
ALLOWED_METHODS = ["GET", "POST", "OPTIONS"]

# Rate limit configuration: max 10 requests per 60-second rolling window per client IP
RATE_LIMIT_REQUESTS = 10
RATE_LIMIT_WINDOW_SECONDS = 60.0

# In-memory sliding window timestamps per client IP
request_timestamps: Dict[str, Deque[float]] = defaultdict(deque)

app = FastAPI(title="Hardened Items API")


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    window_start = now - RATE_LIMIT_WINDOW_SECONDS

    timestamps = request_timestamps[client_ip]

    # Evict timestamps older than the 60-second window
    while timestamps and timestamps[0] <= window_start:
        timestamps.popleft()

    if len(timestamps) >= RATE_LIMIT_REQUESTS:
        retry_after = max(1, int(RATE_LIMIT_WINDOW_SECONDS - (now - timestamps[0])))
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "detail": f"Rate limit exceeded: maximum {RATE_LIMIT_REQUESTS} requests per minute."
            },
            headers={"Retry-After": str(retry_after)},
        )

    timestamps.append(now)
    response = await call_next(request)
    return response


# Added after rate_limit_middleware so CORS headers apply to responses including 429s
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=ALLOWED_METHODS,
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(items.router, prefix="/items", tags=["Items"])


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok"}