import logging
import os
from pathlib import Path

from flask import Flask

from config.settings import Settings
from database.db import init_db
from routes.report_routes import report_bp
from routes.status_routes import status_bp
from routes.upload_routes import upload_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Settings)

    if test_config:
        app.config.update(test_config)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["DATABASE_PATH"]).parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=app.config["LOG_LEVEL"],
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    init_db(app)

    app.register_blueprint(upload_bp)
    app.register_blueprint(status_bp)
    app.register_blueprint(report_bp)

    @app.get("/api/health")
    def health_check():
        return {
            "status": "ok",
            "service": "real-time-data-validation-api",
        }

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
