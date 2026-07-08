from fastapi import FastAPI, Request
from fastapi.responses import Response
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from collections import deque
from datetime import datetime
import uuid
import time

app = FastAPI()

EMAIL = "23f2003725@ds.study.iitm.ac.in"

START_TIME = time.time()

logs = deque(maxlen=100)

REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP Requests"
)


@app.middleware("http")
async def middleware(request: Request, call_next):
    REQUEST_COUNTER.inc()

    request_id = str(uuid.uuid4())

    response = await call_next(request)

    logs.append({
        "level": "INFO",
        "ts": datetime.utcnow().isoformat(),
        "path": request.url.path,
        "request_id": request_id
    })

    return response


@app.get("/work")
def work(n: int):
    total = 0
    for i in range(n):
        total += i

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/healthz")
def healthz():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/logs/tail")
def tail(limit: int = 10):
    return list(logs)[-limit:]