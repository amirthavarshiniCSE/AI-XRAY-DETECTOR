"""Clinician review."""
from .helpers import analyse, register


def test_review_is_saved_and_reaches_the_pdf(user):
    client, settings, headers, _ = user
    result = analyse(client, headers)
    report, label = result["report_id"], result["prediction_scores"][0]["label"]
    url = f"/api/reports/{report}/review"
    body = {"status": "rejected", "verdicts": [{"label": label, "verdict": "disagree"}], "notes": " <x> & y "}

    saved = client.put(url, headers=headers, json=body)
    assert saved.status_code == 200, saved.text
    assert saved.json()["data"]["review"]["notes"] == "<x> & y"
    assert saved.json()["data"]["prediction_scores"] == result["prediction_scores"]  # AI output untouched
    assert not list(settings.storage_path.rglob("report.pdf"))
    assert client.get(f"/api/reports/{report}/download", headers=headers).content.startswith(b"%PDF")

    for bad in ({**body, "status": "maybe"}, {**body, "notes": "n" * 2001},
                {**body, "verdicts": [{"label": "Nope", "verdict": "agree"}]},
                {**body, "verdicts": body["verdicts"] * 2}):
        assert client.put(url, headers=headers, json=bad).status_code == 422
    other, _ = register(client, "b@example.com")
    assert client.put(url, headers=other, json=body).status_code == 404

    history = client.get("/api/history?review_status=rejected", headers=headers).json()["data"]
    assert history["total"] == 1 and history["items"][0]["review_status"] == "rejected"
    assert client.get("/api/history?review_status=pending", headers=headers).json()["data"]["total"] == 0
