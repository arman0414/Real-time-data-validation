from tests.conftest import csv_upload


VALID_CSV = """site_id,employee_id,department,hours_worked,shift_date,incident_count
S001,E1001,Operations,8,2026/06/19,0
S002,E1002,Logistics,7.5,2026/06/20,1
"""


def test_status_api_for_existing_file(client):
    upload_response = client.post(
        "/api/upload",
        data=csv_upload(VALID_CSV),
        content_type="multipart/form-data",
    )
    file_id = upload_response.get_json()["file_id"]

    response = client.get(f"/api/status/{file_id}")
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["file_id"] == file_id
    assert payload["filename"] == "operations_data.csv"
    assert payload["status"] == "completed"
    assert payload["total_records"] == 2
    assert payload["valid_records"] == 2
    assert payload["invalid_records"] == 0
    assert payload["uploaded_at"] is not None
    assert payload["processed_at"] is not None
    assert payload["error_message"] is None


def test_status_api_for_missing_file(client):
    response = client.get("/api/status/999")

    assert response.status_code == 404
    assert response.get_json()["error"] == "File not found"
