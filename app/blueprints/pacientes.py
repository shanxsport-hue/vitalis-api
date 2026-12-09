from flask import Blueprint, jsonify, request
from app import db
from app.models import Paciente

bp_pacientes = Blueprint("pacientes", __name__)


@bp_pacientes.route("/", methods=["GET"])
def get_pacientes():
    pacientes = Paciente.query.all()
    return jsonify([p.to_dict() for p in pacientes]), 200


@bp_pacientes.route("/<int:id>", methods=["GET"])
def get_paciente(id):
    paciente = Paciente.query.get(id)
    if not paciente:
        return jsonify({"error": "No existe el paciente"}), 404
    return jsonify(paciente.to_dict()), 200


@bp_pacientes.route("/", methods=["POST"])
def create_paciente():
    data = request.get_json() or {}
    campos = ["ci", "nombre", "telefono", "fecha_nacimiento"]
    if not all(data.get(c) for c in campos):
        return jsonify({"error": "Faltan campos obligatorios (ci, nombre, telefono, fecha_nacimiento)"}), 400

    nuevo_paciente = Paciente(
        ci=str(data["ci"]).strip(),
        nombre=str(data["nombre"]).strip(),
        telefono=str(data["telefono"]).strip(),
        fecha_nacimiento=str(data["fecha_nacimiento"]).strip(),
    )
    db.session.add(nuevo_paciente)
    db.session.commit()
    return jsonify(nuevo_paciente.to_dict()), 201


@bp_pacientes.route("/<int:id>", methods=["PUT"])
def update_paciente(id):
    paciente = Paciente.query.get(id)
    if not paciente:
        return jsonify({"error": "No existe el paciente"}), 404

    data = request.get_json() or {}
    campos = ["ci", "nombre", "telefono", "fecha_nacimiento"]
    if not all(c in data and data[c] is not None for c in campos):
        return jsonify({"error": "Envie todos los campos (ci, nombre, telefono, fecha_nacimiento)"}), 400

    paciente.ci = str(data["ci"]).strip()
    paciente.nombre = str(data["nombre"]).strip()
    paciente.telefono = str(data["telefono"]).strip()
    paciente.fecha_nacimiento = str(data["fecha_nacimiento"]).strip()
    db.session.commit()
    return jsonify(paciente.to_dict()), 200


@bp_pacientes.route("/<int:id>", methods=["DELETE"])
def delete_paciente(id):
    paciente = Paciente.query.get(id)
    if not paciente:
        return jsonify({"error": "No existe el paciente"}), 404

    db.session.delete(paciente)
    db.session.commit()
    return jsonify({"message": "Paciente eliminado"}), 200