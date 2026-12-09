from flask import current_app

from app import db
from app.models import Rol, Usuario

ROLES = [
    ("admin", "Administrador con acceso total al sistema"),
    ("medico", "Médico: gestiona citas y registra atenciones"),
    ("recepcionista", "Recepción: gestiona pacientes y citas"),
]


def seed_datos():
    """Crea los roles base y un usuario administrador si no existen."""
    for nombre, descripcion in ROLES:
        if not Rol.query.filter_by(nombre=nombre).first():
            db.session.add(Rol(nombre=nombre, descripcion=descripcion))
    db.session.commit()

    email = current_app.config["ADMIN_EMAIL"]
    if not Usuario.query.filter_by(email=email).first():
        rol_admin = Rol.query.filter_by(nombre="admin").first()
        admin = Usuario(nombre="Administrador", email=email, rol_id=rol_admin.id)
        admin.set_password(current_app.config["ADMIN_PASSWORD"])
        db.session.add(admin)
        db.session.commit()