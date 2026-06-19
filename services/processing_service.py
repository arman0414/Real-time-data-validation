import logging
import threading

import pandas as pd
from flask import current_app
from pandas.errors import EmptyDataError, ParserError

from database.db import (
    insert_invalid_records,
    insert_valid_records,
    update_file_counts,
    update_file_status,
)
from services.validation_service import REQUIRED_COLUMNS, validate_dataframe

logger = logging.getLogger(__name__)


def start_file_processing(file_id, file_path):
    app = current_app._get_current_object()
    if app.config.get("PROCESSING_ASYNC", True):
        thread = threading.Thread(target=process_file, args=(app, file_id, file_path), daemon=True)
        thread.start()
        return

    process_file(app, file_id, file_path)


def process_file(app, file_id, file_path):
    with app.app_context():
        try:
            logger.info("Starting CSV processing for file_id=%s", file_id)
            update_file_status(file_id, "processing")

            dataframe = read_csv(file_path)
            if dataframe.empty:
                raise ValueError("Uploaded CSV file is empty")

            dataframe = dataframe.fillna("")
            total_records = len(dataframe)
            valid_records, invalid_records = validate_dataframe(dataframe, file_id)

            insert_valid_records(valid_records)
            insert_invalid_records(invalid_records)
            update_file_counts(file_id, total_records, len(valid_records), len(invalid_records))

            logger.info(
                "Completed CSV processing for file_id=%s total=%s valid=%s invalid=%s",
                file_id,
                total_records,
                len(valid_records),
                len(invalid_records),
            )
        except Exception as exc:
            logger.exception("CSV processing failed for file_id=%s", file_id)
            update_file_status(file_id, "failed", error_message=str(exc), processed=True)


def read_csv(file_path):
    try:
        return pd.read_csv(file_path, dtype=str, keep_default_na=False, usecols=None)
    except EmptyDataError as exc:
        raise ValueError("Uploaded CSV file is empty") from exc
    except ParserError as exc:
        raise ValueError("Bad CSV format") from exc
    except UnicodeDecodeError as exc:
        raise ValueError("CSV file must be valid UTF-8 text") from exc


def required_columns():
    return list(REQUIRED_COLUMNS)
