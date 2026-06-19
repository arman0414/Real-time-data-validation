from tests.conftest import csv_upload


VALID_CSV = """site_id,employee_id,department,hours_worked,shift_date,incident_count
S001,E1001,Operations,8,2026/06/19,0
"""


def test_successful_csv_upload(client):
    response = client.post("/api/upload", data=csv_upload(VALID_CSV), content_type="multipart/form-data")

    assert response.status_code == 201
    payload = response.get_json()
    assert payload["file_id"] == 1
    assert payload["filename"] == "operations_data.csv"
    assert payload["status"] == "queued"
    assert payload["message"] == "File uploaded successfully and processing has started"


def test_upload_with_missing_file(client):
    response = client.post("/api/upload", data={}, content_type="multipart/form-data")

    assert response.status_code == 400
    assert response.get_json()["error"] == "Missing file in multipart form data"


def test_upload_with_non_csv_file(client):
    response = client.post(
        "/api/upload",
        data=csv_upload("not a csv", filename="notes.txt"),
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Only CSV files are supported"
