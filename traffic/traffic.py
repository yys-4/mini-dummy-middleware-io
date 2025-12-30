import os
import random
import time
import requests

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://frontend:3000/order")
MIN_SLEEP = float(os.getenv("MIN_SLEEP", "0.5"))
MAX_SLEEP = float(os.getenv("MAX_SLEEP", "2.0"))


def generate_order_payload() -> dict:
    return {
        "orderId": f"ord-{int(time.time() * 1000)}",
        "item": random.choice(["widget", "gizmo", "bolt", "sprocket"]),
        "quantity": random.randint(1, 5),
        "region": random.choice(["us-east", "eu-west", "ap-south"]),
    }


def main() -> None:
    while True:
        payload = generate_order_payload()
        try:
            response = requests.post(FRONTEND_URL, json=payload, timeout=5)
            print(f"POST {FRONTEND_URL} status={response.status_code} body={response.text[:120]}")
        except Exception as exc:  # noqa: BLE001
            print(f"traffic error: {exc}")
        time.sleep(random.uniform(MIN_SLEEP, MAX_SLEEP))


if __name__ == "__main__":
    main()
