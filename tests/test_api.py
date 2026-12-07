from fastapi.testclient import TestClient

import jobfeed.api as api_module
from jobfeed.api import app
from jobfeed.feed import is_fresher, load

client = TestClient(app)


def test_root_landing_page():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    body = resp.text
    assert "Beep Job Feed API" in body
    assert 'href="/docs"' in body
    assert "https://github.com/vinitk1509/beep-job-feed-backend" in body
    actual_count = len(load(api_module.DATA_PATH))
    assert str(actual_count) in body


def test_health_endpoint_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["service"] == "Beep Job Feed API"
    assert data["jobs_loaded"] == len(load(api_module.DATA_PATH))


def test_health_endpoint_unhealthy_when_dataset_inaccessible(monkeypatch, tmp_path):
    monkeypatch.setattr(api_module, "DATA_PATH", tmp_path / "missing.json")
    resp = client.get("/health")
    assert resp.status_code == 503
    data = resp.json()
    assert data["status"] != "ok"


def test_get_jobs_returns_200_and_list():
    resp = client.get("/jobs")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_default_fresher_only_behavior():
    resp = client.get("/jobs")
    assert resp.status_code == 200
    data = resp.json()
    assert all(is_fresher(job) for job in data)


def test_city_filtering_and_case_insensitivity():
    resp_lower = client.get("/jobs", params={"city": "pune"})
    resp_upper = client.get("/jobs", params={"city": "PUNE"})
    assert resp_lower.status_code == 200
    assert resp_lower.json() == resp_upper.json()
    assert len(resp_lower.json()) > 0
    assert all(job["city"] == "Pune" for job in resp_lower.json())


def test_city_alias_filtering():
    resp = client.get("/jobs", params={"city": "bangalore"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) > 0
    assert all(job["city"] == "Bengaluru" for job in data)


def test_role_searching_and_case_insensitivity():
    resp_lower = client.get("/jobs", params={"q": "analyst"})
    resp_upper = client.get("/jobs", params={"q": "ANALYST"})
    assert resp_lower.status_code == 200
    assert resp_lower.json() == resp_upper.json()
    assert len(resp_lower.json()) > 0
    assert all("analyst" in job["title"].lower() for job in resp_lower.json())


def test_combined_filters():
    resp = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) > 0
    assert all(
        job["city"] == "Pune" and "analyst" in job["title"].lower() and is_fresher(job)
        for job in data
    )


def test_experienced_job_inclusion():
    fresher_count = len(client.get("/jobs").json())
    all_resp = client.get("/jobs", params={"fresher_only": "false"})
    assert all_resp.status_code == 200
    all_data = all_resp.json()
    assert len(all_data) > fresher_count
    assert any(not is_fresher(job) for job in all_data)


def test_empty_search_results():
    resp = client.get("/jobs", params={"q": "nonexistent-role-xyz-999"})
    assert resp.status_code == 200
    assert resp.json() == []


def test_newest_first_sorting():
    resp = client.get("/jobs")
    assert resp.status_code == 200
    dates = [job["posted_on"] for job in resp.json()]
    assert dates == sorted(dates, reverse=True)


def test_working_directory_independence(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    resp = client.get("/jobs")
    assert resp.status_code == 200
    assert len(resp.json()) > 0
