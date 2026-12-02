# Week 7 — API Benchmark

## C1: Naive benchmark

Naive averages below are the average of the three benchmark runs.

| Style | Naive average (ms) | Fair median (ms) | Fair p95 (ms) | Naive rank | Fair rank |
|---|---:|---:|---:|---:|---:|
| REST | Not measured | 1.615 | 2.886 | — | 3 |
| GraphQL | 8.98 | 3.817 | 7.647 | 2 | 4 |
| gRPC | 10.04 | 0.725 | 1.157 | 3 | 2 |
| WebSocket | 6.74 | 0.221 | 0.367 | 1 | 1 |
| Webhook | 34.13 | Not measured | Not measured | 4 | — |

## C2: Fair benchmark

The fair benchmark uses 20 warm-up calls and 300 measured calls.
It reuses the HTTP session, gRPC channel, and WebSocket connection.

| Protocol | Run 1 median (ms) | Run 1 p95 (ms) | Run 2 median (ms) | Run 2 p95 (ms) |
|---|---:|---:|---:|---:|
| REST | 1.866 | 4.385 | 1.615 | 2.886 |
| GraphQL | 3.678 | 6.598 | 3.817 | 7.647 |
| gRPC | 0.618 | 1.109 | 0.725 | 1.157 |
| WebSocket | 0.233 | 0.527 | 0.221 | 0.367 |

## C2 Questions

### 1. Why is the first naive call different?
The first call is often slower because it includes initialization and connection setup.
For gRPC, creating the channel and establishing the HTTP/2 connection adds overhead.
For WebSocket, opening the TCP connection and performing the WebSocket handshake adds overhead.

### 2. Did gRPC win in the fair benchmark?
No. WebSocket had the lowest median latency in my local fair benchmark.
A binary protocol does not automatically win for a very small message because connection reuse,
protocol processing, implementation overhead, and the small payload size all affect latency.

### 3. Why use median and p95?
The median is less affected by unusually slow outliers than the average.
The p95 shows the latency below which 95% of measured calls completed, so it helps describe
the slower tail that the median does not show.

### 4. Why is the naive webhook slower?
The endpoint waits for an artificial 10 ms sleep and then performs an HTTP POST to the callback
receiver. The POST includes request/response and connection-related overhead.

### 5. What changes if client and server are on different machines?
Network round-trip time, bandwidth, congestion, and network conditions add latency.
The results may differ from a local benchmark.
