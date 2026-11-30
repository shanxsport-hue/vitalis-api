from flask import Blueprint, jsonify, request
from app import db
from app.models import Cita, Consultorio, Medico, Paciente

bp_citas = Blueprint("citas", __name__)


@bp_citas.route("/", methods=["GET"])
def get_citas():
    citas = Cita.query.all()
    return jsonify([c.to_dict() for c in citas]), 200


@bp_citas.route("/<int:id>", methods=["GET"])
def get_cita(id):
    cita = Cita.query.get(id)
    if not cita:
        return jsonify({"error": "No existe la cita"}), 404
    return jsonify(cita.to_dict()), 200


@bp_citas.route("/", methods=["POST"])
def create_cita():
    data = request.get_json() or {}
    campos = ["fecha", "hora", "motivo", "paciente_id", "medico_id", "consultorio_id"]
    if not all(data.get(c) is not None and str(data.get(c)).strip() != "" for c in campos):
        return jsonify({
            "error": "Faltan campos obligatorios (fecha, hora, motivo, paciente_id, medico_id, consultorio_id)"
        }), 400

    if not Paciente.query.get(data["paciente_id"]):
        return jsonify({"error": "El paciente indicado no existe"}), 404
    if not Medico.query.get(data["medico_id"]):
        return jsonify({"error": "El medico indicado no existe"}), 404
    if not Consultorio.query.get(data["consultorio_id"]):
        return jsonify({"error": "El consultorio indicado no existe"}), 404

    nueva_cita = Cita(
        fecha=str(data["fecha"]).strip(),
        hora=str(data["hora"]).strip(),
        estado=str(data.get("estado", "programada")).strip(),
        motivo=str(data["motivo"]).strip(),
        paciente_id=int(data["paciente_id"]),
        medico_id=int(data["medico_id"]),
        consultorio_id=int(data["consultorio_id"]),
    )
    db.session.add(nueva_cita)
    db.session.commit()
    return jsonify(nueva_cita.to_dict()), 201


@bp_citas.route("/<int:id>", methods=["PUT"])
def update_cita(id):
    cita = Cita.query.get(id)
    if not cita:
        return jsonify({"error": "No existe la cita"}), 404

    data = request.get_json() or {}
    campos = ["fecha", "hora", "estado", "motivo", "paciente_id", "medico_id", "consultorio_id"]
    if not all(c in data and data[c] is not None for c in campos):
        return jsonify({
            "error": "Envie todos los campos (fecha, hora, estado, motivo, paciente_id, medico_id, consultorio_id)"
        }), 400

    if not Paciente.query.get(data["paciente_id"]):
        return jsonify({"error": "El paciente indicado no existe"}), 404
    if not Medico.query.get(data["medico_id"]):
        return jsonify({"error": "El medico indicado no existe"}), 404
    if not Consultorio.query.get(data["consultorio_id"]):
        return jsonify({"error": "El consultorio indicado no existe"}), 404

    cita.fecha = str(data["fecha"]).strip()
    cita.hora = str(data["hora"]).strip()
    cita.estado = str(data["estado"]).strip()
    cita.motivo = str(data["motivo"]).strip()
    cita.paciente_id = int(data["paciente_id"])
    cita.medico_id = int(data["medico_id"])
    cita.consultorio_id = int(data["consultorio_id"])
    db.session.commit()
    return jsonify(cita.to_dict()), 200


@bp_citas.route("/<int:id>", methods=["DELETE"])
def delete_cita(id):
    cita = Cita.query.get(id)
    if not cita:
        return jsonify({"error": "No existe la cita"}), 404

    db.session.delete(cita)
    db.session.commit()
    return jsonify({"message": "Cita eliminada"}), 200
