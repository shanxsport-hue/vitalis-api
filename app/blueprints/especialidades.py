from flask import Blueprint, jsonify, request
from app import db
from app.models import Especialidad

bp_especialidades = Blueprint("especialidades", __name__)


# GET /especialidades -> Listar todas las especialidades
@bp_especialidades.route("/", methods=["GET"])
def get_especialidades():
    especialidades = Especialidad.query.all()
    return jsonify([esp.to_dict() for esp in especialidades]), 200


# GET /especialidades/<id> -> Obtener una especialidad por ID
@bp_especialidades.route("/<int:id>", methods=["GET"])
def get_especialidad(id):
    especialidad = Especialidad.query.get(id)
    if not especialidad:
        return jsonify({"error": "No existe la especialidad"}), 404
    return jsonify(especialidad.to_dict()), 200


# POST /especialidades -> Crear una especialidad
@bp_especialidades.route("/", methods=["POST"])
def create_especialidad():
    data = request.get_json() or {}

    if not data.get("nombre") or not data.get("descripcion"):
        return jsonify({"error": "Los campos 'nombre' y 'descripcion' son obligatorios"}), 400

    nueva_especialidad = Especialidad(
        nombre=data["nombre"].strip(),
        descripcion=data["descripcion"].strip(),
        activa=data.get("activa", True),
    )
    db.session.add(nueva_especialidad)
    db.session.commit()
    return jsonify(nueva_especialidad.to_dict()), 201


# PUT /especialidades/<id> -> Actualizar una especialidad
@bp_especialidades.route("/<int:id>", methods=["PUT"])
def update_especialidad(id):
    especialidad = Especialidad.query.get(id)
    if not especialidad:
        return jsonify({"error": "No existe la especialidad"}), 404

    data = request.get_json() or {}

    if "nombre" not in data or "descripcion" not in data:
        return jsonify({"error": "Envie 'nombre' y 'descripcion' en la peticion"}), 400

    especialidad.nombre = data["nombre"].strip()
    especialidad.descripcion = data["descripcion"].strip()
    if "activa" in data:
        especialidad.activa = bool(data["activa"])

    db.session.commit()
    return jsonify(especialidad.to_dict()), 200


# DELETE /especialidades/<id> -> Eliminar una especialidad
@bp_especialidades.route("/<int:id>", methods=["DELETE"])
def delete_especialidad(id):
    especialidad = Especialidad.query.get(id)
    if not especialidad:
        return jsonify({"error": "No existe la especialidad"}), 404

    db.session.delete(especialidad)
    db.session.commit()
    return jsonify({"message": "Especialidad eliminada"}), 200