from fastapi.testclient import TestClient

from app.main import create_app
from app.repository import JsonJobRepository


def test_health():
    client = TestClient(create_app())
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_get_jobs_filters_and_sorts_newest_first():
    client = TestClient(create_app())
    resp = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 1
    assert all(job["city"] == "Pune" for job in data)
    assert all("analyst" in job["title"].lower() for job in data)
    dates = [job["posted_on"] for job in data]
    assert dates == sorted(dates, reverse=True)


def test_get_jobs_city_alias_and_fresher_toggle():
    client = TestClient(create_app())
    fresher_resp = client.get("/jobs", params={"city": "bangalore", "fresher_only": "true"})
    all_resp = client.get("/jobs", params={"city": "bangalore", "fresher_only": "false"})
    assert fresher_resp.status_code == 200
    assert all_resp.status_code == 200
    assert all(job["city"] == "Bengaluru" for job in fresher_resp.json())
    assert len(all_resp.json()) >= len(fresher_resp.json())


def test_get_jobs_fuzzy_search_matches_typos():
    client = TestClient(create_app())
    resp = client.get("/jobs", params={"city": "Pune", "q": "anlyst"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 1
    assert any("analyst" in job["title"].lower() for job in data)


def test_get_jobs_rejects_blank_query_params():
    client = TestClient(create_app())
    resp = client.get("/jobs", params={"city": "   "})
    assert resp.status_code == 400
    assert "detail" in resp.json()


def test_get_jobs_validation_error_sanitized():
    client = TestClient(create_app())
    resp = client.get("/jobs", params={"fresher_only": "maybe"})
    assert resp.status_code == 422
    assert resp.json() == {"detail": "Invalid value for fresher_only."}


def test_missing_data_source_returns_503_without_leaking_path(tmp_path):
    missing_file = tmp_path / "does_not_exist.json"
    client = TestClient(create_app(repo=JsonJobRepository(missing_file)))
    resp = client.get("/jobs")
    assert resp.status_code == 503
    body = resp.json()
    assert body == {"detail": "Job data source is currently unavailable."}
    assert str(missing_file) not in resp.text


def test_unexpected_error_returns_500_without_leaking_internals():
    class BrokenRepo:
        def get_all(self):
            raise RuntimeError("secret_db_password=12345")

    client = TestClient(create_app(repo=BrokenRepo()), raise_server_exceptions=False)
    resp = client.get("/jobs")
    assert resp.status_code == 500
    assert resp.json() == {"detail": "An unexpected error occurred."}
    assert "secret_db_password" not in resp.text
