from flask import Blueprint, jsonify, request
from app import db
from app.models import Consultorio, Especialidad, Medico

bp_medicos = Blueprint("medicos", __name__)


@bp_medicos.route("/", methods=["GET"])
def get_medicos():
    medicos = Medico.query.all()
    return jsonify([m.to_dict() for m in medicos]), 200


@bp_medicos.route("/<int:id>", methods=["GET"])
def get_medico(id):
    medico = Medico.query.get(id)
    if not medico:
        return jsonify({"error": "No existe el medico"}), 404
    return jsonify(medico.to_dict()), 200


@bp_medicos.route("/", methods=["POST"])
def create_medico():
    data = request.get_json() or {}
    campos = ["matricula", "nombre", "horario", "especialidad_id", "consultorio_id"]
    if not all(data.get(c) is not None and str(data.get(c)).strip() != "" for c in campos):
        return jsonify({
            "error": "Faltan campos obligatorios (matricula, nombre, horario, especialidad_id, consultorio_id)"
        }), 400

    especialidad = Especialidad.query.get(data["especialidad_id"])
    if not especialidad:
        return jsonify({"error": "La especialidad indicada no existe"}), 404

    consultorio = Consultorio.query.get(data["consultorio_id"])
    if not consultorio:
        return jsonify({"error": "El consultorio indicado no existe"}), 404

    nuevo_medico = Medico(
        matricula=str(data["matricula"]).strip(),
        nombre=str(data["nombre"]).strip(),
        horario=str(data["horario"]).strip(),
        usuario_id=data.get("usuario_id"),
        especialidad_id=int(data["especialidad_id"]),
        consultorio_id=int(data["consultorio_id"]),
    )
    db.session.add(nuevo_medico)
    db.session.commit()
    return jsonify(nuevo_medico.to_dict()), 201


@bp_medicos.route("/<int:id>", methods=["PUT"])
def update_medico(id):
    medico = Medico.query.get(id)
    if not medico:
        return jsonify({"error": "No existe el medico"}), 404

    data = request.get_json() or {}
    campos = ["matricula", "nombre", "horario", "especialidad_id", "consultorio_id"]
    if not all(c in data and data[c] is not None for c in campos):
        return jsonify({
            "error": "Envie todos los campos (matricula, nombre, horario, especialidad_id, consultorio_id)"
        }), 400

    if not Especialidad.query.get(data["especialidad_id"]):
        return jsonify({"error": "La especialidad indicada no existe"}), 404
    if not Consultorio.query.get(data["consultorio_id"]):
        return jsonify({"error": "El consultorio indicado no existe"}), 404

    medico.matricula = str(data["matricula"]).strip()
    medico.nombre = str(data["nombre"]).strip()
    medico.horario = str(data["horario"]).strip()
    medico.especialidad_id = int(data["especialidad_id"])
    medico.consultorio_id = int(data["consultorio_id"])
    if "usuario_id" in data:
        medico.usuario_id = data["usuario_id"]

    db.session.commit()
    return jsonify(medico.to_dict()), 200


@bp_medicos.route("/<int:id>", methods=["DELETE"])
def delete_medico(id):
    medico = Medico.query.get(id)
    if not medico:
        return jsonify({"error": "No existe el medico"}), 404

    db.session.delete(medico)
    db.session.commit()
    return jsonify({"message": "Medico eliminado"}), 200