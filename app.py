from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
import json
import os
import uvicorn

app = FastAPI()

# Enable CORS (fixed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],  # must allow OPTIONS too
    allow_headers=["*"],
)

# Load telemetry data once at startup
with open(os.path.join(os.path.dirname(__file__), "q-vercel-latency.json"), "r") as f:
    telemetry = json.load(f)

@app.post("/metrics")
async def get_metrics(request: Request):
    body = await request.json()
    regions = body.get("regions", [])
    threshold = body.get("threshold_ms", 180)

    response = {}

    for region in regions:
        data = [r for r in telemetry if r["region"] == region]
        if not data:
            continue

        latencies = [r["latency_ms"] for r in data]
        uptimes = [r["uptime_pct"] for r in data]

        avg_latency = float(np.mean(latencies))
        p95_latency = float(np.percentile(latencies, 95))
        avg_uptime = float(np.mean(uptimes))
        breaches = sum(1 for l in latencies if l > threshold)

        response[region] = {
            "avg_latency": round(avg_latency, 2),
            "p95_latency": round(p95_latency, 2),
            "avg_uptime": round(avg_uptime, 3),
            "breaches": breaches,
        }

    return response

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
