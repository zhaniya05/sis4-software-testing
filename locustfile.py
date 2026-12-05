"""
Workload model for SIS 4.

Mix (assumed, there are no analytics for this toy service):
  60 % list items, 30 % view one item, 10 % build a report.
Think time: uniform 0.5-1.5 s (mean 1.0 s).
"""
from locust import HttpUser, between, task


class PracticeUser(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(6)
    def list_items(self):
        self.client.get("/items", name="GET /items")

    @task(3)
    def view_item(self):
        self.client.get("/items/42", name="GET /items/[id]")

    @task(1)
    def report(self):
        self.client.get("/report", name="GET /report")
