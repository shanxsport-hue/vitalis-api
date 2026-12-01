from flask import Blueprint, render_template
from sqlalchemy import func

from app import db
from app.auth_utils import roles_required
from app.models import (Atencion, Cita, Consultorio, Especialidad, Medico,
                        Paciente, Usuario)

bp_panel = Blueprint("panel", __name__)


def _con_porcentaje(filas):
    """Convierte [(etiqueta, total)] en dicts con porcentaje para barras."""
    maximo = max([t for _, t in filas], default=0) or 1
    return [{"etiqueta": e or "—", "total": t, "pct": round(t * 100 / maximo)} for e, t in filas]


@bp_panel.route("/", methods=["GET"])
@roles_required("admin")
def dashboard():
    estados = dict(db.session.query(Cita.estado, func.count(Cita.id)).group_by(Cita.estado).all())

    por_especialidad = (
        db.session.query(Especialidad.nombre, func.count(Cita.id))
        .join(Medico, Medico.especialidad_id == Especialidad.id)
        .join(Cita, Cita.medico_id == Medico.id)
        .group_by(Especialidad.nombre)
        .order_by(func.count(Cita.id).desc())
        .all()
    )
    por_medico = (
        db.session.query(Medico.nombre, func.count(Cita.id))
        .join(Cita, Cita.medico_id == Medico.id)
        .group_by(Medico.nombre)
        .order_by(func.count(Cita.id).desc())
        .limit(5)
        .all()
    )
    por_mes = (
        db.session.query(func.substr(Cita.fecha, 1, 7), func.count(Cita.id))
        .group_by(func.substr(Cita.fecha, 1, 7))
        .order_by(func.substr(Cita.fecha, 1, 7))
        .all()
    )

    total_citas = Cita.query.count()
    atendidas = estados.get("atendida", 0)

    resumen = {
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
            "programada": estados.get("programada", 0),
            "atendida": atendidas,
            "cancelada": estados.get("cancelada", 0),
        },
        "tasa_atencion": round(atendidas * 100 / total_citas) if total_citas else 0,
        "por_especialidad": _con_porcentaje(por_especialidad),
        "por_medico": _con_porcentaje(por_medico),
        "por_mes": _con_porcentaje(por_mes),
    }
    return render_template("panel/index.html", resumen=resumen)
