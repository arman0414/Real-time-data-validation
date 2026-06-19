from flask import Blueprint, jsonify

from database.db import get_file_record, get_invalid_records_for_file

report_bp = Blueprint("report", __name__, url_prefix="/api")


@report_bp.get("/report/<int:file_id>")
def get_report(file_id):
    file_record = get_file_record(file_id)
    if not file_record:
        return jsonify({"error": "File not found"}), 404

    return jsonify(
        {
            "file_id": file_record["id"],
            "filename": file_record["filename"],
            "summary": {
                "total_records": file_record["total_records"],
                "valid_records": file_record["valid_records"],
                "invalid_records": file_record["invalid_records"],
            },
            "errors": get_invalid_records_for_file(file_id),
        }
    )
