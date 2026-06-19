import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


@pytest.fixture()
def client(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(tmp_path / "test_validation_api.db"),
            "UPLOAD_FOLDER": str(tmp_path / "uploads"),
            "PROCESSING_ASYNC": False,
        }
    )
    return app.test_client()


def csv_upload(content, filename="operations_data.csv"):
    return {
        "file": (io.BytesIO(content.encode("utf-8")), filename),
    }
