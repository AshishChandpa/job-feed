from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_jobs_endpoint_filters_by_city_and_query():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)


def test_jobs_endpoint_newest_first():
    dates = [j["posted_on"] for j in client.get("/jobs").json()]
    assert dates == sorted(dates, reverse=True)
