# SIS 4: simple performance test

A Locust load test of a small server that runs on this machine only (`127.0.0.1`).
No public or third-party system is tested.

## How to run

Python 3.10 or newer.

```bash
cd sis4-performance
pip install -r requirements.txt
python run_tests.py
```

The script starts `target.py`, runs five load levels (about 6 minutes), writes the CSV files
and `summary.md` into `results/`, and stops the server. Port 8000 must be free.

To run by hand: `python target.py` in one terminal, then
`locust -f locustfile.py --host http://127.0.0.1:8000` in another, and open http://localhost:8089.

## Target

`target.py` is the Week 12 handout server with three changes:

| Change | Handout | Here |
| --- | --- | --- |
| Workers | 5 | 8 |
| Slow endpoint | none | `GET /report`, 250 ms, same worker pool |
| Listen backlog | 5 (default) | 256 |

`GET /items` and `GET /items/42` take 50 ms.

## Workload model

| Operation | Share | Processing time |
| --- | --- | --- |
| `GET /items` | 60 % | 50 ms |
| `GET /items/42` | 30 % | 50 ms |
| `GET /report` | 10 % | 250 ms |

Think time is uniform 0.5-1.5 s (mean 1.0 s). **The mix is assumed**: there are no analytics for
this server. The assumption is that listing is the most common action and reports are rare.

## Performance requirement

> With **80 concurrent users** on **`GET /items`**: p95 under **120 ms**, p99 under **200 ms**,
> error rate under **1 %**, sustained for **60 s**, on **the laptop below** with **no stored data
> (fixed in-memory response)**.

Note: this requirement was written down after the first run, so it is not an independent target.

**Result: met.** p95 = 76 ms, p99 = 140 ms, errors 0 %. At 120 users it is not met
(p95 = 210 ms, p99 = 300 ms).

## Test conditions

| Item | Value |
| --- | --- |
| Date | 2026-12-05 |
| Machine | AMD Ryzen 5 7640HS (6 cores, 12 threads), 31.2 GB RAM |
| OS | Windows 11 Home 10.0.26300 |
| Software | Python 3.13.2, Locust 2.48.0, one Locust process |
| Network | loopback; load generator and target on the same machine |
| Data | none, the server returns a small fixed JSON |
| Load levels | 40, 80, 120, 160, 200 users, spawn rate 40/s |
| Duration | 60 s per level; statistics reset after all users have spawned (measured window about 55-60 s) |
| Repetitions | one run per level |

## Results

All operations together:

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
| --- | --- | --- | --- | --- | --- |
| 40 | 37.5 | 52 | 250 | 250 | 0 % |
| 80 | 73.7 | 52 | 250 | 270 | 0 % |
| 120 | 106.8 | 100 | 300 | 390 | 0 % |
| 160 | 114.7 | 380 | 610 | 720 | 0 % |
| 200 | 113.9 | 740 | 950 | 1100 | 0 % |

The combined p95 at low load is the slow endpoint: `/report` is about 10 % of requests, more
than the 5 % above the p95 line. So `GET /items` is shown separately:

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
| --- | --- | --- | --- | --- | --- |
| 40 | 22.5 | 52 | 53 | 210 | 0 % |
| 80 | 43.7 | 52 | 76 | 140 | 0 % |
| 120 | 62.7 | 88 | 210 | 300 | 0 % |
| 160 | 68.8 | 360 | 560 | 670 | 0 % |
| 200 | 68.9 | 730 | 900 | 960 | 0 % |

All operations and levels: [results/summary.md](results/summary.md).

## Prediction and the gap

The prediction is in [PREDICTION.md](PREDICTION.md), written before the first run.

| Users | Predicted req/s | Measured req/s | Predicted mean response | Measured mean response |
| --- | --- | --- | --- | --- |
| 40 | 37 | 37.5 | not predicted | 77 ms |
| 80 | 75 | 73.7 | not predicted | 79 ms |
| 120 | 105-112 | 106.8 | not predicted | 124 ms |
| 160 | 114 | 114.7 | about 400 ms | 393 ms |
| 200 | 114 | 113.9 | about 750 ms | 744 ms |

**What matched.** Throughput, the plateau and the mean response above saturation are close to
Little's Law.

**What the prediction missed.**

- Queueing starts well before the calculated knee of 122 users. At 120 users the p95 of
  `GET /items` is already 210 ms, four times its value at 40 users. The calculation uses averages:
  it gives the capacity, not the waiting caused by requests arriving at random and by `/report`
  holding a worker five times longer.
- I predicted only "little queueing" at 80 users; `GET /items` p95 rose from 53 to 76 ms.

**Capacity slightly below theory.** With the mix actually sent at 160 and 200 users
(9.6 % and 9.9 % reports) the theoretical capacity is 115.5 and 114.7 req/s; measured 114.7 and
113.9, about 0.7 % less. Likely causes, not measured separately: the response is written while
the worker slot is still held, `sleep` can overshoot, thread scheduling, and Locust sharing the CPU.

The match is this close because the server only sleeps. A real service with CPU work or a
database would not behave so neatly.

## Conclusion

The knee is at about **120 users (roughly 110 req/s)**. Past it, throughput stays at about
114 req/s while p50 grows from 100 ms (120 users) to 380 ms (160) and 740 ms (200). Nothing fails:
the extra load turns into waiting, so the error rate alone would not show the problem.

If this were a real system, the next step would be to give `/report` its own small worker pool
and measure `GET /items` again: reports are about 10 % of requests but about a third of the
processing time.

## Limitations

- One run per level; p99 at the lower levels rests on few requests and is noisy (for example
  `GET /items` p99 210 ms at 40 users against 140 ms at 80).
- The console showed `ConnectionAbortedError` / `ConnectionResetError` messages from the server.
  Locust recorded no failed requests. My reading is that they come from clients closing
  connections when a level stops, but I did not verify it.
