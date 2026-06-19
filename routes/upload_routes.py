from flask import Blueprint, jsonify, request

from services.file_service import create_upload_record, is_csv_file, save_uploaded_file
from services.processing_service import start_file_processing

upload_bp = Blueprint("upload", __name__, url_prefix="/api")


@upload_bp.post("/upload")
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "Missing file in multipart form data"}), 400

    uploaded_file = request.files["file"]
    if not uploaded_file.filename:
        return jsonify({"error": "No selected file"}), 400

    if not is_csv_file(uploaded_file.filename):
        return jsonify({"error": "Only CSV files are supported"}), 400

    original_filename, saved_path = save_uploaded_file(uploaded_file)
    file_id = create_upload_record(original_filename)
    start_file_processing(file_id, saved_path)

    return jsonify(
        {
            "file_id": file_id,
            "filename": original_filename,
            "status": "queued",
            "message": "File uploaded successfully and processing has started",
        }
    ), 201
