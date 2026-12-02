"""A fairer benchmark: warm-up, many runs, median and p95, connections reused."""
import statistics
import time

import grpc
import requests
from websockets.sync.client import connect

import service_pb2
import service_pb2_grpc

WARMUP, RUNS = 20, 300


def measure(call):
    for _ in range(WARMUP):
        call()

    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        call()
        times.append((time.perf_counter() - start) * 1000)

    times.sort()
    median = statistics.median(times)
    p95 = times[int(len(times) * 0.95)]
    return median, p95


http = requests.Session()

channel = grpc.insecure_channel("127.0.0.1:50051")
stub = service_pb2_grpc.SpeedTestStub(channel)

tests = {
    "REST (GET)": lambda: http.get(
        "http://127.0.0.1:8000/rest/ping",
        params={"message": "Test"}
    ),
    "GraphQL": lambda: http.post(
        "http://127.0.0.1:8000/graphql",
        json={"query": '{ ping(message: "Test") }'}
    ),
    "gRPC": lambda: stub.Ping(
        service_pb2.PingRequest(message="Test")
    ),
}

with connect("ws://127.0.0.1:8000/ws-echo") as ws:
    tests["WebSocket"] = lambda: (ws.send("Test"), ws.recv())

    print(f"{'PROTOCOL':<12} | {'median ms':>9} | {'p95 ms':>7}")
    for name, call in tests.items():
        median, p95 = measure(call)
        print(f"{name:<12} | {median:9.3f} | {p95:7.3f}")

channel.close()
http.close()
