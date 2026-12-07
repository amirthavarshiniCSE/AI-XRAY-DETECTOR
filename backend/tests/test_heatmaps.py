"""Per-category Grad-CAM."""
from .helpers import analyse, register


def test_heatmap_for_each_category(user):
    client, _, headers, _ = user
    result = analyse(client, headers)
    base = f"/api/reports/{result['report_id']}/heatmaps"
    assert client.get(f"{base}/1/overlay", headers=headers).status_code == 404

    for index, score in enumerate(result["prediction_scores"]):
        made = client.post(base, headers=headers, json={"label": score["label"]})
        assert made.status_code == 200, made.text
        assert made.json()["data"]["index"] == index
        assert client.get(f"{base}/{index}/overlay", headers=headers).content.startswith(b"\x89PNG")

    assert client.post(base, headers=headers, json={"label": "Nope"}).status_code == 422
    other, _ = register(client, "b@example.com")
    assert client.post(base, headers=other, json={"label": "Atelectasis"}).status_code == 404
    assert client.get(f"{base}/0/overlay", headers=other).status_code == 404
    assert client.get(f"{base}/0/original", headers=headers).status_code == 422


def test_heatmap_refused_after_model_change(user):
    client, settings, headers, _ = user
    from .helpers import database

    result = analyse(client, headers)
    database(settings).predictions.update_one({}, {"$set": {"model_version": "older"}})
    r = client.post(f"/api/reports/{result['report_id']}/heatmaps", headers=headers, json={"label": "Atelectasis"})
    assert r.status_code == 409
