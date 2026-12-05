# Prediction (written before the first run)

Written on 2026-12-05, before `run_tests.py` was executed for the first time.
Drafted with AI help (Claude), see `AI_APPENDIX.md`.

Little's Law: L = λ × W.

**Mean processing time per request**
0.6 × 0.05 + 0.3 × 0.05 + 0.1 × 0.25 = **0.070 s**

**Server capacity**
8 workers / 0.070 s = **114 req/s**

**Requests per second from one user at low load**
1 / (think 1.0 s + response 0.07 s) = **0.93 req/s**

**Users at the knee**
114 × 1.07 = **about 122 users**

| Users | Predicted req/s | Predicted behaviour |
| --- | --- | --- |
| 40 | 37 | p50 about 50 ms, p95 about 250 ms (the /report requests are 10 % of the mix) |
| 80 | 75 | little queueing, p95 slightly above 250 ms |
| 120 | 105-112 | at the knee, response times start to grow |
| 160 | 114 (flat) | mean response = 160 / 114 - 1.0 = about 0.4 s |
| 200 | 114 (flat) | mean response = 200 / 114 - 1.0 = about 0.75 s |

Error rate: 0 % at every level (the server queues requests, it does not reject them).
