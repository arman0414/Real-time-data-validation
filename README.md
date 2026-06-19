# Real Time Data Validation API

A production-style Flask backend for uploading, validating, processing, and reporting on operational workforce CSV files.

## Overview

Real Time Data Validation API accepts workforce operations data as CSV uploads, validates each row against business rules, stores clean rows in SQLite, stores rejected rows with clear explanations, and exposes status and report APIs so users can see exactly what happened during processing.

The project is intentionally designed to be interview friendly. It uses a modular Flask structure, a small service layer, SQLite persistence, background processing with Python threading, automated tests, Docker support, sample data, and GitHub Actions CI.

## Problem Statement

Operations teams often receive workforce data from spreadsheets or exports. Those files can contain missing employees, bad dates, negative hours, duplicate rows, and schema mismatches. If bad records enter downstream systems, reporting and staffing decisions become unreliable.

This API solves that problem by validating data at the ingestion boundary and preserving both accepted and rejected rows for auditability.

## Why This Project Matters

This project demonstrates practical backend engineering skills:

- Designing REST APIs around a real workflow.
- Separating routes, services, validation, and database access.
- Handling background work while keeping upload responses fast.
- Persisting processing status and validation outcomes.
- Writing tests for success paths and failure paths.
- Packaging the service with Docker and CI.

## Features

- CSV upload endpoint using multipart form data.
- SQLite database setup on application startup.
- Background CSV processing with Python threading.
- File lifecycle tracking through queued, processing, completed, and failed states.
- Row-level validation with clear error messages.
- Separate tables for valid and invalid records.
- JSON APIs for health checks, status, and validation reports.
- Sample valid and invalid CSV files.
- Pytest test suite.
- Dockerfile for local containerized execution.
- GitHub Actions workflow for CI.

## Tech Stack

- Python 3.10+
- Flask
- SQLite
- pandas
- pytest
- Docker
- GitHub Actions
- Standard Python logging

## Architecture Overview

The API follows a simple layered design:

- Routes handle HTTP request and response logic.
- Services contain upload helpers, CSV validation, and processing workflow.
- Database helpers centralize SQLite access and write operations.
- The background thread runs the processing flow after the upload record is created.

Processing flow:

1. The user uploads a CSV file to `/api/upload`.
2. The API stores the file in `uploads/`.
3. A row is inserted into the `files` table with status `queued`.
4. A background thread updates the file to `processing`.
5. pandas reads the CSV.
6. Required columns and row-level rules are validated.
7. Valid rows are inserted into `valid_records`.
8. Invalid rows are inserted into `invalid_records`.
9. Counts are written back to the `files` table.
10. The file status becomes `completed`, or `failed` if an unexpected error occurs.

## Folder Structure

```text
real-time-data-validation-api/
  app.py
  requirements.txt
  README.md
  Dockerfile
  .gitignore
  config/
    settings.py
  database/
    db.py
    schema.sql
  routes/
    upload_routes.py
    status_routes.py
    report_routes.py
  services/
    file_service.py
    validation_service.py
    processing_service.py
  tests/
    test_health.py
    test_upload.py
    test_validation.py
    test_status.py
    test_report.py
  sample_data/
    valid_operations_data.csv
    invalid_operations_data.csv
  uploads/
    .gitkeep
  .github/
    workflows/
      ci.yml
```

## API Endpoints

### Health Check

```http
GET /api/health
```

Response:

```json
{
  "status": "ok",
  "service": "real-time-data-validation-api"
}
```

### Upload CSV

```http
POST /api/upload
Content-Type: multipart/form-data
```

Form field:

- `file`: CSV file

Response:

```json
{
  "file_id": 1,
  "filename": "operations_data.csv",
  "status": "queued",
  "message": "File uploaded successfully and processing has started"
}
```

### File Status

```http
GET /api/status/1
```

Response:

```json
{
  "file_id": 1,
  "filename": "operations_data.csv",
  "status": "completed",
  "total_records": 100,
  "valid_records": 92,
  "invalid_records": 8,
  "uploaded_at": "2026-06-19T12:00:00+00:00",
  "processed_at": "2026-06-19T12:00:05+00:00",
  "error_message": null
}
```

### Validation Report

```http
GET /api/report/1
```

Response:

```json
{
  "file_id": 1,
  "filename": "operations_data.csv",
  "summary": {
    "total_records": 100,
    "valid_records": 92,
    "invalid_records": 8
  },
  "errors": [
    {
      "row_number": 4,
      "error_reason": "Missing employee_id"
    }
  ]
}
```

## CSV Schema

Uploaded CSV files must contain these columns:

```text
site_id
employee_id
department
hours_worked
shift_date
incident_count
```

Example:

```csv
site_id,employee_id,department,hours_worked,shift_date,incident_count
S001,E1001,Operations,8,2026/06/19,0
```

## Validation Rules

- The uploaded file must be a CSV file.
- Required columns must be present.
- `site_id` cannot be empty.
- `employee_id` cannot be empty.
- `department` cannot be empty.
- `hours_worked` must be numeric.
- `hours_worked` cannot be negative.
- `hours_worked` cannot be greater than 24.
- `shift_date` must use `YYYY/MM/DD` or `YYYY-MM-DD`.
- `incident_count` must be numeric.
- `incident_count` cannot be negative.
- Duplicate rows are marked invalid.
- Empty files fail gracefully with a clear error message.
- Bad CSV format fails gracefully with a clear error message.

## Sample Request

```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@sample_data/valid_operations_data.csv"
```

Check status:

```bash
curl http://localhost:5000/api/status/1
```

View validation report:

```bash
curl http://localhost:5000/api/report/1
```

## Run Locally

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the Flask app:

```bash
python app.py
```

The API will be available at:

```text
http://localhost:5000
```

## Run Tests

```bash
pytest
```

The tests use a temporary SQLite database and upload folder so they do not affect local application data.

## Run With Docker

Build the image:

```bash
docker build . -t real-time-data-validation-api
```

Run the container:

```bash
docker run -p 5000:5000 real-time-data-validation-api
```

Then call:

```bash
curl http://localhost:5000/api/health
```

## CI Workflow

The GitHub Actions workflow in `.github/workflows/ci.yml` runs on push and pull request. It checks out the repository, sets up Python 3.10, installs dependencies from `requirements.txt`, and runs `pytest`.

If any test fails, the workflow fails. This gives the project a clean baseline for future changes.

## Database Tables

`files` tracks uploaded files and their processing status.

`valid_records` stores rows that pass validation.

`invalid_records` stores rejected rows with row numbers, raw JSON data, and human-readable error reasons.

## Future Improvements

- Add pagination for large validation reports.
- Add authentication for production deployments.
- Move background processing to a queue such as Celery or RQ.
- Add CSV size limits per user or tenant.
- Add metrics for processing duration and validation failure categories.
- Support exporting invalid records as a correction file.

## Resume Bullets

- Developed a Flask based backend service to upload, validate, process, and store CSV files into SQL tables with structured error handling.
- Implemented validation rules for missing values, duplicate records, invalid dates, incorrect data types, and schema mismatches.
- Designed processing status tracking to monitor uploaded files through queued, processing, completed, and failed states.
- Added unit tests and a GitHub Actions CI workflow to validate file parsing, database writes, and API error responses.
