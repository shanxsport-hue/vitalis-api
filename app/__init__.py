import os

from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError

db = SQLAlchemy()
migrate = Migrate()


@event.listens_for(Engine, "connect")
def _activar_claves_foraneas(dbapi_connection, connection_record):
    # SQLite no valida claves foráneas por defecto; se activan aquí.
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///vitalis.sqlite"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "clave_secreta_vitalis_dev")

    en_render = os.environ.get("RENDER") == "true"
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=en_render,
        ADMIN_EMAIL=os.environ.get("ADMIN_EMAIL", "admin@vitalis.com").strip().lower(),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD", "" if en_render else "admin123"),
    )
    if en_render and (
        not os.environ.get("SECRET_KEY")
        or not app.config["ADMIN_PASSWORD"]
        or app.config["ADMIN_PASSWORD"] == "admin123"
    ):
        raise RuntimeError("Configure SECRET_KEY y ADMIN_PASSWORD segura en Render")
    if test_config:
        app.config.update(test_config)

    app.url_map.strict_slashes = False
    db.init_app(app)
    migrate.init_app(app, db)

    from app import models  # noqa: F401
    from app.blueprints.atenciones import bp_atenciones
    from app.blueprints.auth import bp_auth
    from app.blueprints.citas import bp_citas
    from app.blueprints.consultorios import bp_consultorios
    from app.blueprints.especialidades import bp_especialidades
    from app.blueprints.estadisticas import bp_estadisticas
    from app.blueprints.medicos import bp_medicos
    from app.blueprints.pacientes import bp_pacientes
    from app.blueprints.panel import bp_panel
    from app.blueprints.web import bp_web

    app.register_blueprint(bp_especialidades, url_prefix="/especialidades")
    app.register_blueprint(bp_pacientes, url_prefix="/pacientes")
    app.register_blueprint(bp_consultorios, url_prefix="/consultorios")
    app.register_blueprint(bp_medicos, url_prefix="/medicos")
    app.register_blueprint(bp_citas, url_prefix="/citas")
    app.register_blueprint(bp_atenciones, url_prefix="/atenciones")
    app.register_blueprint(bp_auth, url_prefix="/auth")
    app.register_blueprint(bp_estadisticas, url_prefix="/estadisticas")
    app.register_blueprint(bp_panel, url_prefix="/panel")
    app.register_blueprint(bp_web)

    from app.auth_utils import proteger_api

    app.before_request(proteger_api)

    with app.app_context():
        db.create_all()
        from app.seed import seed_datos

        seed_datos()

    @app.errorhandler(IntegrityError)
    def _integridad(error):
        db.session.rollback()
        return jsonify({"error": "Operación inválida: dato duplicado o con registros relacionados"}), 409

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.route("/")
    def home():
        return jsonify({"message": "Bienvenido a VitalisAPI"})

    return app