from tests.conftest import csv_upload


INVALID_CSV = """site_id,employee_id,department,hours_worked,shift_date,incident_count
S001,E1001,Operations,8,2026/06/19,0
S002,,Logistics,8,2026/06/19,0
S003,E1003,Operations,-1,2026/06/20,0
S004,E1004,Operations,8,not-a-date,0
"""


def test_report_api_for_existing_file(client):
    upload_response = client.post(
        "/api/upload",
        data=csv_upload(INVALID_CSV),
        content_type="multipart/form-data",
    )
    file_id = upload_response.get_json()["file_id"]

    response = client.get(f"/api/report/{file_id}")
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["file_id"] == file_id
    assert payload["summary"] == {
        "total_records": 4,
        "valid_records": 1,
        "invalid_records": 3,
    }
    assert len(payload["errors"]) == 3
    assert payload["errors"][0]["row_number"] == 3
    assert "Missing employee_id" in payload["errors"][0]["error_reason"]
    assert "hours_worked cannot be negative" in payload["errors"][1]["error_reason"]
    assert "Invalid shift_date format" in payload["errors"][2]["error_reason"]


def test_report_api_for_missing_file(client):
    response = client.get("/api/report/999")

    assert response.status_code == 404
    assert response.get_json()["error"] == "File not found"
