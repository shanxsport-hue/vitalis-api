from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash
from app import db


class Rol(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(40), unique=True, nullable=False)
    descripcion = db.Column(db.String(150), nullable=False)

    usuarios = db.relationship("Usuario", backref="rol", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
        }


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    activo = db.Column(db.Boolean, default=True, nullable=False)
    rol_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)

    medico = db.relationship("Medico", backref="usuario", uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "email": self.email,
            "activo": self.activo,
            "rol_id": self.rol_id,
            "rol": self.rol.nombre if self.rol else None,
        }


class Especialidad(db.Model):
    __tablename__ = "especialidades"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), unique=True, nullable=False)
    descripcion = db.Column(db.String(200), nullable=False)
    activa = db.Column(db.Boolean, default=True, nullable=False)

    medicos = db.relationship("Medico", backref="especialidad", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "activa": self.activa,
        }


class Consultorio(db.Model):
    __tablename__ = "consultorios"

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(30), unique=True, nullable=False)
    piso = db.Column(db.String(30), nullable=False)
    equipamiento = db.Column(db.String(200), nullable=False)

    medicos = db.relationship("Medico", backref="consultorio", lazy=True)
    citas = db.relationship("Cita", backref="consultorio", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "codigo": self.codigo,
            "piso": self.piso,
            "equipamiento": self.equipamiento,
        }


class Medico(db.Model):
    __tablename__ = "medicos"

    id = db.Column(db.Integer, primary_key=True)
    matricula = db.Column(db.String(40), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    horario = db.Column(db.String(100), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=True)
    especialidad_id = db.Column(
        db.Integer, db.ForeignKey("especialidades.id"), nullable=False
    )
    consultorio_id = db.Column(
        db.Integer, db.ForeignKey("consultorios.id"), nullable=False
    )

    citas = db.relationship("Cita", backref="medico", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "matricula": self.matricula,
            "nombre": self.nombre,
            "horario": self.horario,
            "usuario_id": self.usuario_id,
            "especialidad_id": self.especialidad_id,
            "especialidad": self.especialidad.nombre if self.especialidad else None,
            "consultorio_id": self.consultorio_id,
            "consultorio": self.consultorio.codigo if self.consultorio else None,
        }


class Paciente(db.Model):
    __tablename__ = "pacientes"

    id = db.Column(db.Integer, primary_key=True)
    ci = db.Column(db.String(30), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    telefono = db.Column(db.String(30), nullable=False)
    fecha_nacimiento = db.Column(db.String(20), nullable=False)

    citas = db.relationship("Cita", backref="paciente", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "ci": self.ci,
            "nombre": self.nombre,
            "telefono": self.telefono,
            "fecha_nacimiento": self.fecha_nacimiento,
        }


class Cita(db.Model):
    __tablename__ = "citas"

    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.String(20), nullable=False)
    hora = db.Column(db.String(20), nullable=False)
    estado = db.Column(db.String(30), default="programada", nullable=False)
    motivo = db.Column(db.String(200), nullable=False)
    paciente_id = db.Column(db.Integer, db.ForeignKey("pacientes.id"), nullable=False)
    medico_id = db.Column(db.Integer, db.ForeignKey("medicos.id"), nullable=False)
    consultorio_id = db.Column(
        db.Integer, db.ForeignKey("consultorios.id"), nullable=False
    )

    atencion = db.relationship("Atencion", backref="cita", uselist=False)

    def to_dict(self):
        return {
            "id": self.id,
            "fecha": self.fecha,
            "hora": self.hora,
            "estado": self.estado,
            "motivo": self.motivo,
            "paciente_id": self.paciente_id,
            "paciente": self.paciente.nombre if self.paciente else None,
            "medico_id": self.medico_id,
            "medico": self.medico.nombre if self.medico else None,
            "consultorio_id": self.consultorio_id,
            "consultorio": self.consultorio.codigo if self.consultorio else None,
        }


class Atencion(db.Model):
    __tablename__ = "atenciones"

    id = db.Column(db.Integer, primary_key=True)
    diagnostico = db.Column(db.Text, nullable=False)
    receta = db.Column(db.Text, nullable=False)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    cita_id = db.Column(db.Integer, db.ForeignKey("citas.id"), unique=True, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "diagnostico": self.diagnostico,
            "receta": self.receta,
            "fecha_registro": self.fecha_registro.isoformat(),
            "cita_id": self.cita_id,
        }