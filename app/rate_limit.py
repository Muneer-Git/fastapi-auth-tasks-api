from time import time
from fastapi import HTTPException, status, Request
WINDOW = 60  # seconds
LIMIT = 120  # requests per window per IP
bucket = {}
async def limit(request: Request):
    ip = request.client.host if request.client else "anon"
    now = int(time()) // WINDOW
    k = (ip, now)
    bucket[k] = bucket.get(k, 0) + 1
    if bucket[k] > LIMIT:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")
