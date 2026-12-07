"""Dashboard statistics."""
from .helpers import analyse, register


def test_summary_counts_only_own_data(user):
    client, _, headers, _ = user
    report = analyse(client, headers)["report_id"]
    analyse(client, headers)
    client.put(f"/api/reports/{report}/review", headers=headers, json={"status": "confirmed"})
    data = client.get("/api/analytics/summary", headers=headers).json()["data"]
    assert data["patients"] == 1 and data["analyses"] == 2
    assert data["review_status"] == {"pending": 1, "confirmed": 1, "rejected": 0, "needs_follow_up": 0}
    assert len(data["by_month"]) == 6 and data["by_month"][-1]["count"] == 2
    other, _ = register(client, "b@example.com")
    assert client.get("/api/analytics/summary", headers=other).json()["data"]["analyses"] == 0
