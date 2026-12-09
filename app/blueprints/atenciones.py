from flask import Blueprint, jsonify, request
from app import db
from app.models import Atencion, Cita

bp_atenciones = Blueprint("atenciones", __name__)


@bp_atenciones.route("/", methods=["GET"])
def get_atenciones():
    atenciones = Atencion.query.all()
    return jsonify([a.to_dict() for a in atenciones]), 200


@bp_atenciones.route("/<int:id>", methods=["GET"])
def get_atencion(id):
    atencion = Atencion.query.get(id)
    if not atencion:
        return jsonify({"error": "No existe la atencion"}), 404
    return jsonify(atencion.to_dict()), 200


@bp_atenciones.route("/", methods=["POST"])
def create_atencion():
    data = request.get_json() or {}
    campos = ["diagnostico", "receta", "cita_id"]
    if not all(data.get(c) is not None and str(data.get(c)).strip() != "" for c in campos):
        return jsonify({"error": "Faltan campos obligatorios (diagnostico, receta, cita_id)"}), 400

    cita = Cita.query.get(data["cita_id"])
    if not cita:
        return jsonify({"error": "La cita indicada no existe"}), 404

    if Atencion.query.filter_by(cita_id=int(data["cita_id"])).first():
        return jsonify({"error": "Ya existe una atencion registrada para esta cita"}), 400

    nueva_atencion = Atencion(
        diagnostico=str(data["diagnostico"]).strip(),
        receta=str(data["receta"]).strip(),
        cita_id=int(data["cita_id"]),
    )
    cita.estado = "atendida"
    db.session.add(nueva_atencion)
    db.session.commit()
    return jsonify(nueva_atencion.to_dict()), 201


@bp_atenciones.route("/<int:id>", methods=["PUT"])
def update_atencion(id):
    atencion = Atencion.query.get(id)
    if not atencion:
        return jsonify({"error": "No existe la atencion"}), 404

    data = request.get_json() or {}
    if not all(c in data and data[c] is not None for c in ["diagnostico", "receta"]):
        return jsonify({"error": "Envie 'diagnostico' y 'receta'"}), 400

    atencion.diagnostico = str(data["diagnostico"]).strip()
    atencion.receta = str(data["receta"]).strip()
    db.session.commit()
    return jsonify(atencion.to_dict()), 200


@bp_atenciones.route("/<int:id>", methods=["DELETE"])
def delete_atencion(id):
    atencion = Atencion.query.get(id)
    if not atencion:
        return jsonify({"error": "No existe la atencion"}), 404

    db.session.delete(atencion)
    db.session.commit()
    return jsonify({"message": "Atencion eliminada"}), 200