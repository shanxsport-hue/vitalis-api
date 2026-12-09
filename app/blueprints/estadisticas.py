from flask import Blueprint, jsonify
from app.models import Atencion, Cita, Consultorio, Especialidad, Medico, Paciente, Usuario

bp_estadisticas = Blueprint("estadisticas", __name__)


@bp_estadisticas.route("/resumen", methods=["GET"])
def get_resumen():
    total_citas = Cita.query.count()
    citas_programadas = Cita.query.filter_by(estado="programada").count()
    citas_atendidas = Cita.query.filter_by(estado="atendida").count()

    return jsonify({
        "totales": {
            "usuarios": Usuario.query.count(),
            "especialidades": Especialidad.query.count(),
            "consultorios": Consultorio.query.count(),
            "medicos": Medico.query.count(),
            "pacientes": Paciente.query.count(),
            "citas": total_citas,
            "atenciones": Atencion.query.count(),
        },
        "citas_por_estado": {
            "programada": citas_programadas,
            "atendida": citas_atendidas,
        },
    }), 200