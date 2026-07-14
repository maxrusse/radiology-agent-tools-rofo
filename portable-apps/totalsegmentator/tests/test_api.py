from fastapi.testclient import TestClient
from pathlib import Path

from app.main import app


def test_health_and_static_app() -> None:
    client = TestClient(app)
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    page = client.get("/")
    assert page.status_code == 200
    assert "TotalSegmentator Lokal" in page.text


def test_scan_prepare_and_slice_api(synthetic_dicom_series: Path) -> None:
    client = TestClient(app)
    scan = client.post("/api/scan", json={"path": str(synthetic_dicom_series)})
    assert scan.status_code == 200
    scan_data = scan.json()
    assert len(scan_data["series"]) == 1
    assert scan_data["series"][0]["can_process"] is True

    prepared = client.post(
        "/api/prepare",
        json={"scan_id": scan_data["scan_id"], "series_id": scan_data["series"][0]["id"]},
    )
    assert prepared.status_code == 200
    job = prepared.json()
    assert job["state"] == "prepared"
    image = client.get(
        f"/api/jobs/{job['id']}/slice",
        params={"index": 2, "level": 40, "width": 400, "opacity": 0.55},
    )
    assert image.status_code == 200
    assert image.headers["content-type"] == "image/png"
    assert image.content.startswith(b"\x89PNG")

