from flask import Blueprint, jsonify

from database.db import get_file_record

status_bp = Blueprint("status", __name__, url_prefix="/api")


@status_bp.get("/status/<int:file_id>")
def get_status(file_id):
    file_record = get_file_record(file_id)
    if not file_record:
        return jsonify({"error": "File not found"}), 404

    return jsonify(
        {
            "file_id": file_record["id"],
            "filename": file_record["filename"],
            "status": file_record["status"],
            "total_records": file_record["total_records"],
            "valid_records": file_record["valid_records"],
            "invalid_records": file_record["invalid_records"],
            "uploaded_at": file_record["uploaded_at"],
            "processed_at": file_record["processed_at"],
            "error_message": file_record["error_message"],
        }
    )
