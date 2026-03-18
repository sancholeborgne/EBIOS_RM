from __future__ import annotations

from pathlib import Path

from flask import Flask

from . import db, routes


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=str(Path(app.instance_path) / "ebios_rm.sqlite"),
    )

    if test_config is not None:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    app.register_blueprint(routes.bp)

    if test_config is None:
        with app.app_context():
            db.ensure_database()

    return app


app = create_app()
