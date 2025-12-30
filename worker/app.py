import logging
import os
import random
import time
from flask import Flask, jsonify, request
from middleware import MWOptions, mw_tracker, record_exception
from opentelemetry import trace

mw_tracker(
    MWOptions(
        service_name=os.getenv("MW_SERVICE_NAME", "worker"),
        access_token=os.getenv("MW_API_KEY"),
        target=os.getenv("MW_TARGET"),
        project_name=os.getenv("MW_PROJECT_NAME", "order-demo"),
        console_exporter=os.getenv("MW_CONSOLE_EXPORTER", "false").lower() == "true",
    )
)

app = Flask(__name__)
tracer = trace.get_tracer(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("worker")


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "worker"})


@app.post("/process")
def process_order():
    payload = request.get_json(silent=True) or {}
    order_id = payload.get("orderId", f"ord-{int(time.time())}")
    item = payload.get("item", "widget")
    quantity = int(payload.get("quantity", 1))
    region = payload.get("region", random.choice(["us-east", "eu-west", "ap-south"]))

    with tracer.start_as_current_span("worker.process_order") as span:
        span.set_attribute("order.id", order_id)
        span.set_attribute("order.item", item)
        span.set_attribute("order.quantity", quantity)
        span.set_attribute("order.region", region)

        simulate_inventory_check(item)
        simulate_payment(order_id, quantity)
        delay = round(random.uniform(0.2, 1.0), 3)
        time.sleep(delay)
        span.set_attribute("order.processing_delay_ms", int(delay * 1000))

        try:
            if random.random() < 0.15:
                raise RuntimeError("simulated processing failure")
            result = {
                "orderId": order_id,
                "item": item,
                "quantity": quantity,
                "delay_ms": int(delay * 1000),
                "status": "processed",
                "region": region,
            }
            logger.info("order processed", extra={"orderId": order_id, "region": region, "quantity": quantity})
            return jsonify(result)
        except Exception as exc:  # noqa: BLE001
            record_exception(exc)
            span.record_exception(exc)
            span.set_attribute("order.status", "failed")
            return jsonify({"error": str(exc), "orderId": order_id}), 500


def simulate_inventory_check(item: str) -> None:
    with tracer.start_as_current_span("worker.inventory_check") as span:
        span.set_attribute("inventory.item", item)
        time.sleep(random.uniform(0.05, 0.2))
        if random.random() < 0.1:
            span.set_attribute("inventory.backorder", True)
        else:
            span.set_attribute("inventory.backorder", False)


def simulate_payment(order_id: str, quantity: int) -> None:
    with tracer.start_as_current_span("worker.payment") as span:
        span.set_attribute("payment.order_id", order_id)
        span.set_attribute("payment.units", quantity)
        time.sleep(random.uniform(0.05, 0.15))
        if random.random() < 0.05:
            err = RuntimeError("payment gateway timeout")
            span.record_exception(err)
            raise err


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
