from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///vitalis.sqlite"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = "clave_secreta_vitalis"

    db.init_app(app)
    migrate.init_app(app, db)

    from app import models  # noqa: F401
    from app.blueprints.consultorios import bp_consultorios
    from app.blueprints.especialidades import bp_especialidades
    from app.blueprints.medicos import bp_medicos
    from app.blueprints.pacientes import bp_pacientes
    from app.blueprints.auth import bp_auth
    from app.blueprints.estadisticas import bp_estadisticas

    app.register_blueprint(bp_especialidades, url_prefix="/especialidades")
    app.register_blueprint(bp_pacientes, url_prefix="/pacientes")
    app.register_blueprint(bp_consultorios, url_prefix="/consultorios")
    app.register_blueprint(bp_medicos, url_prefix="/medicos")
    app.register_blueprint(bp_auth, url_prefix="/auth")
    app.register_blueprint(bp_estadisticas, url_prefix="/estadisticas")

    @app.route("/")
    def home():
        return jsonify({"message": "Bienvenido a VitalisAPI"})

    return app