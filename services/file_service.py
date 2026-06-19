from pathlib import Path
from uuid import uuid4

from flask import current_app
from werkzeug.utils import secure_filename

from database.db import create_file_record


def is_csv_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() == "csv"


def save_uploaded_file(uploaded_file):
    original_filename = secure_filename(uploaded_file.filename)
    unique_filename = f"{uuid4().hex}_{original_filename}"
    upload_folder = Path(current_app.config["UPLOAD_FOLDER"])
    upload_folder.mkdir(parents=True, exist_ok=True)
    saved_path = upload_folder / unique_filename
    uploaded_file.save(saved_path)
    return original_filename, str(saved_path)


def create_upload_record(filename):
    return create_file_record(filename)
