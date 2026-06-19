import json
from datetime import datetime

import pandas as pd

REQUIRED_COLUMNS = [
    "site_id",
    "employee_id",
    "department",
    "hours_worked",
    "shift_date",
    "incident_count",
]


def validate_required_columns(columns):
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in columns]
    if missing_columns:
        return f"Missing required columns: {', '.join(missing_columns)}"
    return None


def validate_dataframe(dataframe, file_id):
    schema_error = validate_required_columns(dataframe.columns)
    if schema_error:
        raise ValueError(schema_error)

    valid_records = []
    invalid_records = []
    duplicate_mask = dataframe[REQUIRED_COLUMNS].duplicated(keep=False)

    for index, row in dataframe.iterrows():
        row_data = {column: _normalize_raw_value(row[column]) for column in REQUIRED_COLUMNS}
        errors, normalized_record = validate_row(row_data, is_duplicate=bool(duplicate_mask.iloc[index]))
        row_number = index + 2

        if errors:
            invalid_records.append(
                {
                    "file_id": file_id,
                    "row_number": row_number,
                    "error_reason": "; ".join(errors),
                    "raw_data": json.dumps(row_data, sort_keys=True),
                }
            )
        else:
            normalized_record["file_id"] = file_id
            valid_records.append(normalized_record)

    return valid_records, invalid_records


def validate_row(row_data, is_duplicate=False):
    errors = []
    normalized_record = {}

    for field in ["site_id", "employee_id", "department"]:
        value = str(row_data.get(field, "")).strip()
        if not value:
            errors.append(f"Missing {field}")
        normalized_record[field] = value

    hours_worked = _parse_float(row_data.get("hours_worked"))
    if hours_worked is None:
        errors.append("hours_worked must be numeric")
    elif hours_worked < 0:
        errors.append("hours_worked cannot be negative")
    elif hours_worked > 24:
        errors.append("hours_worked cannot be greater than 24")
    normalized_record["hours_worked"] = hours_worked

    shift_date = _parse_date(row_data.get("shift_date"))
    if shift_date is None:
        errors.append("Invalid shift_date format")
    normalized_record["shift_date"] = shift_date

    incident_count = _parse_int(row_data.get("incident_count"))
    if incident_count is None:
        errors.append("incident_count must be numeric")
    elif incident_count < 0:
        errors.append("incident_count cannot be negative")
    normalized_record["incident_count"] = incident_count

    if is_duplicate:
        errors.append("Duplicate row")

    return errors, normalized_record


def _parse_float(value):
    if str(value).strip() == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_int(value):
    if str(value).strip() == "":
        return None
    try:
        numeric_value = float(value)
    except (TypeError, ValueError):
        return None
    if not numeric_value.is_integer():
        return None
    return int(numeric_value)


def _parse_date(value):
    text_value = str(value).strip()
    if not text_value:
        return None

    for date_format in ("%Y/%m/%d", "%Y-%m-%d"):
        try:
            return datetime.strptime(text_value, date_format).date().isoformat()
        except ValueError:
            continue
    return None


def _normalize_raw_value(value):
    if pd.isna(value):
        return ""
    return str(value).strip()
