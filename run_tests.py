"""
Starts target.py, runs Locust headless at several load levels, saves the CSV
files into results/ and prints the summary table.

Run:  python run_tests.py
"""
import csv
import pathlib
import subprocess
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).parent
RESULTS = HERE / "results"
HOST = "http://127.0.0.1:8000"   # never point this at a system you do not own
LEVELS = [40, 80, 120, 160, 200]
SPAWN_RATE = 40
RUN_TIME = "60s"


def run_level(users):
    subprocess.run(
        [sys.executable, "-m", "locust", "-f", "locustfile.py", "--host", HOST,
         "--headless", "--users", str(users), "--spawn-rate", str(SPAWN_RATE),
         "--run-time", RUN_TIME, "--reset-stats", "--only-summary",
         "--csv", f"results/users_{users}"],
        cwd=HERE, check=False,
    )


def summary():
    lines = ["| Users | Operation | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for users in LEVELS:
        with open(RESULTS / f"users_{users}_stats.csv", newline="") as f:
            for row in csv.DictReader(f):
                total = int(row["Request Count"])
                errors = int(row["Failure Count"]) / total * 100 if total else 0
                name = "All" if row["Name"] == "Aggregated" else row["Name"]
                lines.append(
                    f"| {users} | {name} | {total} | {float(row['Requests/s']):.1f} | "
                    f"{row['50%']} | {row['95%']} | {row['99%']} | {errors:.2f} % |")
    text = "\n".join(lines) + "\n"
    (RESULTS / "summary.md").write_text(text, encoding="utf-8")
    print(text)


def main():
    RESULTS.mkdir(exist_ok=True)
    server = subprocess.Popen([sys.executable, "target.py"], cwd=HERE)
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(HOST + "/items", timeout=1)
                break
            except OSError:
                time.sleep(0.2)
        if server.poll() is not None:
            sys.exit("target.py did not start (is port 8000 busy?)")
        for users in LEVELS:
            print(f"=== {users} users ===", flush=True)
            run_level(users)
            time.sleep(3)   # let the queue drain before the next level
    finally:
        server.terminate()
    summary()


if __name__ == "__main__":
    main()
