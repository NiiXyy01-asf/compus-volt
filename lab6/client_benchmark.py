import threading
import time

import grpc
import requests
import uvicorn
from fastapi import FastAPI
from websockets.sync.client import connect

import service_pb2
import service_pb2_grpc


# Receiver for webhook benchmark
webhook_receiver = FastAPI()
webhook_event = threading.Event()


@webhook_receiver.post("/callback")
def callback(data: dict):
    webhook_event.set()
    return {"received": True}


def run_receiver():
    uvicorn.run(
        webhook_receiver,
        host="127.0.0.1",
        port=9000,
        log_level="critical"
    )


threading.Thread(target=run_receiver, daemon=True).start()
time.sleep(2)


def benchmark_grpc():
    start = time.perf_counter()

    with grpc.insecure_channel("127.0.0.1:50051") as channel:
        stub = service_pb2_grpc.SpeedTestStub(channel)
        stub.Ping(service_pb2.PingRequest(message="Test"))

    return (time.perf_counter() - start) * 1000


def benchmark_websocket():
    start = time.perf_counter()

    with connect("ws://127.0.0.1:8000/ws") as ws:
        ws.send("Test")
        ws.recv()

    return (time.perf_counter() - start) * 1000


def benchmark_graphql():
    start = time.perf_counter()

    requests.post(
        "http://127.0.0.1:8000/graphql",
        json={"query": '{ ping(message: "Test") }'}
    )

    return (time.perf_counter() - start) * 1000


def benchmark_webhook():
    start = time.perf_counter()
    webhook_event.clear()

    requests.post(
        "http://127.0.0.1:8000/trigger-webhook",
        json={
            "target_url": "http://127.0.0.1:9000/callback",
            "message": "Test"
        }
    )

    webhook_event.wait(timeout=5)
    return (time.perf_counter() - start) * 1000


print("Protocol       Average (ms)       Runs (ms)")

benchmarks = [
    ("gRPC", benchmark_grpc),
    ("WebSocket", benchmark_websocket),
    ("GraphQL", benchmark_graphql),
    ("Webhook", benchmark_webhook),
]

for name, func in benchmarks:
    times = [func() for _ in range(5)]
    average = sum(times) / len(times)

    print(f"{name:<14} {average:>10.2f}       {[round(t, 2) for t in times]}")
