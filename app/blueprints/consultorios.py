from flask import Blueprint, jsonify, request
from app import db
from app.models import Consultorio

bp_consultorios = Blueprint("consultorios", __name__)


@bp_consultorios.route("/", methods=["GET"])
def get_consultorios():
    consultorios = Consultorio.query.all()
    return jsonify([c.to_dict() for c in consultorios]), 200


@bp_consultorios.route("/<int:id>", methods=["GET"])
def get_consultorio(id):
    consultorio = Consultorio.query.get(id)
    if not consultorio:
        return jsonify({"error": "No existe el consultorio"}), 404
    return jsonify(consultorio.to_dict()), 200


@bp_consultorios.route("/", methods=["POST"])
def create_consultorio():
    data = request.get_json() or {}
    campos = ["codigo", "piso", "equipamiento"]
    if not all(data.get(c) for c in campos):
        return jsonify({"error": "Faltan campos obligatorios (codigo, piso, equipamiento)"}), 400

    nuevo_consultorio = Consultorio(
        codigo=str(data["codigo"]).strip(),
        piso=str(data["piso"]).strip(),
        equipamiento=str(data["equipamiento"]).strip(),
    )
    db.session.add(nuevo_consultorio)
    db.session.commit()
    return jsonify(nuevo_consultorio.to_dict()), 201


@bp_consultorios.route("/<int:id>", methods=["PUT"])
def update_consultorio(id):
    consultorio = Consultorio.query.get(id)
    if not consultorio:
        return jsonify({"error": "No existe el consultorio"}), 404

    data = request.get_json() or {}
    campos = ["codigo", "piso", "equipamiento"]
    if not all(c in data and data[c] is not None for c in campos):
        return jsonify({"error": "Envie todos los campos (codigo, piso, equipamiento)"}), 400

    consultorio.codigo = str(data["codigo"]).strip()
    consultorio.piso = str(data["piso"]).strip()
    consultorio.equipamiento = str(data["equipamiento"]).strip()
    db.session.commit()
    return jsonify(consultorio.to_dict()), 200


@bp_consultorios.route("/<int:id>", methods=["DELETE"])
def delete_consultorio(id):
    consultorio = Consultorio.query.get(id)
    if not consultorio:
        return jsonify({"error": "No existe el consultorio"}), 404

    db.session.delete(consultorio)
    db.session.commit()
    return jsonify({"message": "Consultorio eliminado"}), 200