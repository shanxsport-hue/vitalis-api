from flask import Blueprint, jsonify, request, session
from app import db
from app.models import Rol, Usuario

bp_auth = Blueprint("auth", __name__)


@bp_auth.route("/roles", methods=["GET"])
def get_roles():
    roles = Rol.query.all()
    return jsonify([r.to_dict() for r in roles]), 200


@bp_auth.route("/roles", methods=["POST"])
def create_rol():
    data = request.get_json() or {}
    if not data.get("nombre") or not data.get("descripcion"):
        return jsonify({"error": "Los campos 'nombre' y 'descripcion' son obligatorios"}), 400

    nombre = str(data["nombre"]).strip().lower()
    if Rol.query.filter_by(nombre=nombre).first():
        return jsonify({"error": "El rol ya existe"}), 400

    nuevo_rol = Rol(
        nombre=nombre,
        descripcion=str(data["descripcion"]).strip(),
    )
    db.session.add(nuevo_rol)
    db.session.commit()
    return jsonify(nuevo_rol.to_dict()), 201


@bp_auth.route("/usuarios", methods=["GET"])
def get_usuarios():
    usuarios = Usuario.query.all()
    return jsonify([u.to_dict() for u in usuarios]), 200


@bp_auth.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    campos = ["nombre", "email", "password", "rol_id"]
    if not all(data.get(c) is not None and str(data.get(c)).strip() != "" for c in campos):
        return jsonify({"error": "Faltan campos obligatorios (nombre, email, password, rol_id)"}), 400

    email = str(data["email"]).strip().lower()
    if Usuario.query.filter_by(email=email).first():
        return jsonify({"error": "El correo ya esta registrado"}), 400

    rol = Rol.query.get(data["rol_id"])
    if not rol:
        return jsonify({"error": "El rol indicado no existe"}), 404

    usuario = Usuario(
        nombre=str(data["nombre"]).strip(),
        email=email,
        rol_id=int(data["rol_id"]),
        activo=bool(data.get("activo", True)),
    )
    usuario.set_password(str(data["password"]))

    db.session.add(usuario)
    db.session.commit()
    return jsonify(usuario.to_dict()), 201


@bp_auth.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return jsonify({"error": "Debe enviar 'email' y 'password'"}), 400

    usuario = Usuario.query.filter_by(email=email).first()
    if not usuario or not usuario.check_password(password):
        return jsonify({"error": "Credenciales invalidas"}), 401

    if not usuario.activo:
        return jsonify({"error": "Usuario inactivo"}), 403

    session.clear()
    session["user_id"] = usuario.id
    return jsonify({
        "message": "Inicio de sesion exitoso",
        "usuario": usuario.to_dict(),
    }), 200


@bp_auth.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Sesion cerrada"}), 200


@bp_auth.route("/me", methods=["GET"])
def me():
    from app.auth_utils import usuario_actual

    return jsonify(usuario_actual().to_dict()), 200
