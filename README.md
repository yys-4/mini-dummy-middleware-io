# Middleware.io Observability Demo

Dummy "Order Processing" microservices with Middleware.io instrumentation for traces, logs, and profiling signals. Includes built-in traffic to light up the dashboard fast.

## Stack
- frontend (Node.js + `@middleware.io/node-apm`): receives `/order`, proxies to worker, has `/slow` and `/boom` demo endpoints.
- worker (Python/Flask + `middleware-io`): processes orders, simulates inventory + payment spans, injects latency and occasional errors.
- traffic (Python): continuously posts orders with random regions/items to generate noise.

## Prereqs
- Docker + Docker Compose
- Middleware account with API key and target URL (`https://<YOUR_UID>.middleware.io:443` for direct/serverless mode)

## Setup
1) Copy env and fill secrets (do not commit):
   ```bash
   cp .env.example .env
   # set MW_API_KEY and MW_TARGET in .env
   ```
   - Direct/serverless: `MW_TARGET=https://<YOUR_UID>.middleware.io:443`
   - Host agent mode: leave `MW_TARGET` empty and set `MW_AGENT_SERVICE=172.17.0.1` (Docker bridge) if the Middleware agent runs on the host.

2) Launch the stack:
   ```bash
   docker compose up --build
   ```

3) Watch logs (optional):
   ```bash
   docker compose logs -f frontend worker traffic
   ```

Within ~2–3 minutes you should see services `frontend` and `worker` under Middleware APM (Traces, Service Map, Logs). Traffic runs by default.

## Endpoints
- POST http://localhost:3000/order  
  body: `{ "item": "widget", "quantity": 2, "region": "us-east" }`
- GET  http://localhost:3000/slow   (adds random latency, emits warning log)
- GET  http://localhost:3000/boom   (intentional 500 to generate error spans/logs)
- GET  http://localhost:5000/health

## What to expect in Middleware
- Traces with spans: frontend handler → worker `inventory_check` → worker `payment` → worker processing.
- Attributes: `order.id`, `order.region`, `inventory.backorder`, `payment.units`, `order.processing_delay_ms`.
- Errors: ~15% worker failures plus `/boom` endpoint; see in Traces and Logs.
- Logs: frontend warnings/errors, worker structured logs tied to spans.
- Metrics/profiling: provided by the SDK defaults once traffic flows.

## Tuning traffic
- Adjust `MIN_SLEEP` / `MAX_SLEEP` in `.env` to change request rate.
- Stop automated traffic if you prefer manual calls: `docker compose stop traffic`.

## Troubleshooting
- No data: ensure `MW_API_KEY` and `MW_TARGET` (or `MW_AGENT_SERVICE`) are set, then restart `docker compose up --build`.
- Debug locally: set `MW_CONSOLE_EXPORTER=true` in `.env` to echo telemetry.
- Connectivity to worker: the frontend uses `http://worker:5000/process` inside the compose network; errors like `getaddrinfo ENOTFOUND worker` usually mean the worker container died—check its logs.
