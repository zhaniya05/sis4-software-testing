"""
target.py - the system under test for SIS 4. Based on the Week 12 handout.

Run it:   python target.py
It listens on http://127.0.0.1:8000 (this machine only).

Changes compared with the handout version:
  1. WORKERS raised from 5 to 8.
  2. New endpoint /report that is deliberately slow (250 ms instead of 50 ms).
     It shares the worker pool, so slow requests delay the fast ones.
  3. Listen backlog raised from 5 to 256, so that many users connecting at once
     are not refused before they even reach the worker pool.
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = 8           # how many requests the server works on at once
WORK_SECONDS = 0.05   # processing time of a normal request
SLOW_SECONDS = 0.25   # processing time of GET /report

gate = threading.Semaphore(WORKERS)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        work = SLOW_SECONDS if self.path == "/report" else WORK_SECONDS
        with gate:                      # only WORKERS get through here at a time
            time.sleep(work)
            body = json.dumps({"ok": True, "path": self.path}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, *args):
        pass                            # quiet, so you can watch Locust instead


class Server(ThreadingHTTPServer):
    request_queue_size = 256


if __name__ == "__main__":
    print("listening on http://127.0.0.1:8000")
    print(f"workers: {WORKERS}, normal: {WORK_SECONDS} s, /report: {SLOW_SECONDS} s")
    Server(("127.0.0.1", 8000), Handler).serve_forever()
