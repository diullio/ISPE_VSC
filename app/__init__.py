from flask import Flask

from .config import BASE_DIR, Config
from .extensions import db


def create_app(config_class: type[Config] = Config) -> Flask:
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
        static_url_path="/static",
    )
    app.config.from_object(config_class)

    db.init_app(app)

    from .routes.admin import bp as admin_bp
    from .routes.audit import bp as audit_bp
    from .routes.dashboard import bp as dashboard_bp
    from .routes.fmea import bp as fmea_bp
    from .routes.inventory import bp as inventory_bp
    from .routes.monitoring import bp as monitoring_bp
    from .routes.xai import bp as xai_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(fmea_bp)
    app.register_blueprint(monitoring_bp)
    app.register_blueprint(audit_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(xai_bp)

    with app.app_context():
        from . import models  # noqa: F401

        db.create_all()

    return app
