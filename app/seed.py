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

    if not Usuario.query.filter_by(email="admin@vitalis.com").first():
        rol_admin = Rol.query.filter_by(nombre="admin").first()
        admin = Usuario(nombre="Administrador", email="admin@vitalis.com", rol_id=rol_admin.id)
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
