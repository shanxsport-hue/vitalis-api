from flask import Blueprint, render_template
from app.models import Atencion, Cita, Consultorio, Especialidad, Medico, Paciente, Usuario

bp_panel = Blueprint("panel", __name__)


@bp_panel.route("/", methods=["GET"])
def dashboard():
    resumen = {
        "totales": {
            "usuarios": Usuario.query.count(),
            "especialidades": Especialidad.query.count(),
            "consultorios": Consultorio.query.count(),
            "medicos": Medico.query.count(),
            "pacientes": Paciente.query.count(),
            "citas": Cita.query.count(),
            "atenciones": Atencion.query.count(),
        },
        "citas_por_estado": {
            "programada": Cita.query.filter_by(estado="programada").count(),
            "atendida": Cita.query.filter_by(estado="atendida").count(),
        },
    }
    return render_template("panel/index.html", resumen=resumen)