import pandas as pd

from services.validation_service import validate_dataframe, validate_row


def test_validation_for_missing_required_values():
    errors, _ = validate_row(
        {
            "site_id": "S001",
            "employee_id": "",
            "department": "",
            "hours_worked": "8",
            "shift_date": "2026/06/19",
            "incident_count": "0",
        }
    )

    assert "Missing employee_id" in errors
    assert "Missing department" in errors


def test_validation_for_invalid_dates():
    errors, _ = validate_row(
        {
            "site_id": "S001",
            "employee_id": "E1001",
            "department": "Operations",
            "hours_worked": "8",
            "shift_date": "06-19-2026",
            "incident_count": "0",
        }
    )

    assert "Invalid shift_date format" in errors


def test_validation_for_negative_numbers():
    errors, _ = validate_row(
        {
            "site_id": "S001",
            "employee_id": "E1001",
            "department": "Operations",
            "hours_worked": "-1",
            "shift_date": "2026/06/19",
            "incident_count": "-2",
        }
    )

    assert "hours_worked cannot be negative" in errors
    assert "incident_count cannot be negative" in errors


def test_validation_for_duplicate_rows():
    dataframe = pd.DataFrame(
        [
            {
                "site_id": "S001",
                "employee_id": "E1001",
                "department": "Operations",
                "hours_worked": "8",
                "shift_date": "2026/06/19",
                "incident_count": "0",
            },
            {
                "site_id": "S001",
                "employee_id": "E1001",
                "department": "Operations",
                "hours_worked": "8",
                "shift_date": "2026/06/19",
                "incident_count": "0",
            },
        ]
    )

    valid_records, invalid_records = validate_dataframe(dataframe, file_id=1)

    assert valid_records == []
    assert len(invalid_records) == 2
    assert all("Duplicate row" in record["error_reason"] for record in invalid_records)
