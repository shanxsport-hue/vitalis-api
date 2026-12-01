from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from sqlalchemy.exc import IntegrityError

from app import db
from app.auth_utils import login_required, usuario_actual
from app.models import (Atencion, Cita, Consultorio, Especialidad, Medico,
                        Paciente, Rol, Usuario)

bp_web = Blueprint("web", __name__)


def _opciones(modelo, etiqueta):
    return lambda: [(o.id, etiqueta(o)) for o in modelo.query.order_by(modelo.id).all()]


ESTADOS = lambda: [(e, e) for e in ("programada", "atendida", "cancelada")]


def _atencion_post_save(obj):
    cita = Cita.query.get(obj.cita_id)
    if cita:
        cita.estado = "atendida"


# Configuración de cada módulo: columnas de la tabla y campos del formulario.
MODULOS = {
    "especialidades": {
        "titulo": "Especialidades", "modelo": Especialidad, "roles": ["admin"],
        "columnas": [("Nombre", "nombre"), ("Descripción", "descripcion"), ("Activa", "activa")],
        "campos": [
            {"name": "nombre", "label": "Nombre", "tipo": "text", "req": True},
            {"name": "descripcion", "label": "Descripción", "tipo": "text", "req": True},
            {"name": "activa", "label": "Activa", "tipo": "checkbox", "default": True},
        ],
    },
    "consultorios": {
        "titulo": "Consultorios", "modelo": Consultorio, "roles": ["admin"],
        "columnas": [("Código", "codigo"), ("Piso", "piso"), ("Equipamiento", "equipamiento")],
        "campos": [
            {"name": "codigo", "label": "Código", "tipo": "text", "req": True},
            {"name": "piso", "label": "Piso", "tipo": "text", "req": True},
            {"name": "equipamiento", "label": "Equipamiento", "tipo": "text", "req": True},
        ],
    },
    "pacientes": {
        "titulo": "Pacientes", "modelo": Paciente, "roles": ["admin", "recepcionista"],
        "columnas": [("CI", "ci"), ("Nombre", "nombre"), ("Teléfono", "telefono"),
                     ("Nacimiento", "fecha_nacimiento")],
        "campos": [
            {"name": "ci", "label": "CI", "tipo": "text", "req": True},
            {"name": "nombre", "label": "Nombre completo", "tipo": "text", "req": True},
            {"name": "telefono", "label": "Teléfono", "tipo": "text", "req": True},
            {"name": "fecha_nacimiento", "label": "Fecha de nacimiento", "tipo": "date", "req": True},
        ],
    },
    "medicos": {
        "titulo": "Médicos", "modelo": Medico, "roles": ["admin"],
        "columnas": [("Matrícula", "matricula"), ("Nombre", "nombre"), ("Horario", "horario"),
                     ("Especialidad", "especialidad.nombre"), ("Consultorio", "consultorio.codigo")],
        "campos": [
            {"name": "matricula", "label": "Matrícula", "tipo": "text", "req": True},
            {"name": "nombre", "label": "Nombre", "tipo": "text", "req": True},
            {"name": "horario", "label": "Horario", "tipo": "text", "req": True},
            {"name": "especialidad_id", "label": "Especialidad", "tipo": "select", "req": True,
             "opciones": _opciones(Especialidad, lambda o: o.nombre)},
            {"name": "consultorio_id", "label": "Consultorio", "tipo": "select", "req": True,
             "opciones": _opciones(Consultorio, lambda o: o.codigo)},
            {"name": "usuario_id", "label": "Usuario asociado (opcional)", "tipo": "select",
             "req": False, "opciones": _opciones(Usuario, lambda o: f"{o.nombre} ({o.email})")},
        ],
    },
    "citas": {
        "titulo": "Citas", "modelo": Cita, "roles": ["admin", "recepcionista", "medico"],
        "columnas": [("Fecha", "fecha"), ("Hora", "hora"), ("Paciente", "paciente.nombre"),
                     ("Médico", "medico.nombre"), ("Consultorio", "consultorio.codigo"),
                     ("Estado", "estado")],
        "campos": [
            {"name": "fecha", "label": "Fecha", "tipo": "date", "req": True},
            {"name": "hora", "label": "Hora", "tipo": "time", "req": True},
            {"name": "motivo", "label": "Motivo", "tipo": "text", "req": True},
            {"name": "estado", "label": "Estado", "tipo": "select", "req": True,
             "opciones": ESTADOS, "default": "programada"},
            {"name": "paciente_id", "label": "Paciente", "tipo": "select", "req": True,
             "opciones": _opciones(Paciente, lambda o: f"{o.nombre} ({o.ci})")},
            {"name": "medico_id", "label": "Médico", "tipo": "select", "req": True,
             "opciones": _opciones(Medico, lambda o: o.nombre)},
            {"name": "consultorio_id", "label": "Consultorio", "tipo": "select", "req": True,
             "opciones": _opciones(Consultorio, lambda o: o.codigo)},
        ],
    },
    "atenciones": {
        "titulo": "Atenciones", "modelo": Atencion, "roles": ["admin", "medico"],
        "post_save": _atencion_post_save,
        "columnas": [("Cita", "cita_id"), ("Paciente", "cita.paciente.nombre"),
                     ("Diagnóstico", "diagnostico"), ("Registrada", "fecha_registro")],
        "campos": [
            {"name": "cita_id", "label": "Cita", "tipo": "select", "req": True,
             "opciones": _opciones(Cita, lambda o: f"#{o.id} · {o.fecha} {o.hora} · {o.paciente.nombre}")},
            {"name": "diagnostico", "label": "Diagnóstico", "tipo": "textarea", "req": True},
            {"name": "receta", "label": "Receta", "tipo": "textarea", "req": True},
        ],
    },
    "usuarios": {
        "titulo": "Usuarios", "modelo": Usuario, "roles": ["admin"],
        "columnas": [("Nombre", "nombre"), ("Email", "email"), ("Rol", "rol.nombre"),
                     ("Activo", "activo")],
        "campos": [
            {"name": "nombre", "label": "Nombre", "tipo": "text", "req": True},
            {"name": "email", "label": "Email", "tipo": "email", "req": True},
            {"name": "password", "label": "Contraseña", "tipo": "password", "req": True},
            {"name": "rol_id", "label": "Rol", "tipo": "select", "req": True,
             "opciones": _opciones(Rol, lambda o: o.nombre)},
            {"name": "activo", "label": "Activo", "tipo": "checkbox", "default": True},
        ],
    },
    "roles": {
        "titulo": "Roles", "modelo": Rol, "roles": ["admin"],
        "columnas": [("Nombre", "nombre"), ("Descripción", "descripcion")],
        "campos": [
            {"name": "nombre", "label": "Nombre", "tipo": "text", "req": True},
            {"name": "descripcion", "label": "Descripción", "tipo": "text", "req": True},
        ],
    },
}


@bp_web.app_context_processor
def inyectar_usuario():
    usuario = usuario_actual()
    modulos = []
    if usuario:
        modulos = [(k, m["titulo"]) for k, m in MODULOS.items() if usuario.rol.nombre in m["roles"]]
    return {"usuario_actual": usuario, "modulos_menu": modulos}


def _valor(obj, ruta):
    for parte in ruta.split("."):
        obj = getattr(obj, parte, None)
        if obj is None:
            return ""
    if isinstance(obj, bool):
        return "Sí" if obj else "No"
    if hasattr(obj, "strftime"):
        return obj.strftime("%Y-%m-%d %H:%M")
    return obj


def _modulo_o_redirect(clave):
    """Devuelve (config, None) si el usuario puede usar el módulo, o (None, respuesta)."""
    usuario = usuario_actual()
    config = MODULOS.get(clave)
    if not config:
        flash("Módulo inexistente.", "danger")
        return None, redirect(url_for("web.inicio"))
    if usuario.rol.nombre not in config["roles"]:
        flash("No tienes permiso para acceder a ese módulo.", "danger")
        return None, redirect(url_for("web.inicio"))
    return config, None


def _convertir(campo, crudo):
    tipo = campo["tipo"]
    if tipo == "checkbox":
        return crudo == "on"
    crudo = (crudo or "").strip()
    if crudo == "":
        return None
    if tipo == "select" and campo["name"].endswith("_id"):
        return int(crudo)
    return crudo


# ---------- Autenticación ----------
@bp_web.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        usuario = Usuario.query.filter_by(email=email).first()
        if not usuario or not usuario.check_password(password):
            flash("Credenciales inválidas.", "danger")
        elif not usuario.activo:
            flash("Tu usuario está inactivo.", "danger")
        else:
            session.clear()
            session["user_id"] = usuario.id
            flash(f"Bienvenido, {usuario.nombre}.", "success")
            if usuario.rol.nombre == "admin":
                return redirect(url_for("panel.dashboard"))
            return redirect(url_for("web.inicio"))
    return render_template("login.html")


@bp_web.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("web.login"))


# ---------- CRUD genérico ----------
@bp_web.route("/gestion/")
@login_required
def inicio():
    return render_template("gestion/index.html")


@bp_web.route("/gestion/<modulo>/")
@login_required
def lista(modulo):
    config, resp = _modulo_o_redirect(modulo)
    if resp:
        return resp
    registros = config["modelo"].query.order_by(config["modelo"].id).all()
    filas = [
        {"id": r.id, "celdas": [_valor(r, attr) for _, attr in config["columnas"]]}
        for r in registros
    ]
    return render_template("gestion/lista.html", modulo=modulo, config=config, filas=filas)


def _render_form(modulo, config, obj, valores):
    campos = []
    for c in config["campos"]:
        c = dict(c)
        if c["tipo"] == "select":
            c["lista"] = c["opciones"]()
        campos.append(c)
    return render_template("gestion/form.html", modulo=modulo, config=config,
                           campos=campos, obj=obj, valores=valores)


def _guardar(modulo, config, obj):
    nuevo = obj is None
    datos = {}
    for c in config["campos"]:
        datos[c["name"]] = _convertir(c, request.form.get(c["name"]))
        requerido = c.get("req") and c["tipo"] != "checkbox"
        if c["tipo"] == "password" and not nuevo:
            requerido = False
        if requerido and datos[c["name"]] is None:
            flash(f"El campo «{c['label']}» es obligatorio.", "danger")
            return None, False
    obj = obj or config["modelo"]()
    for c in config["campos"]:
        if c["tipo"] == "password":
            if datos[c["name"]]:
                obj.set_password(datos[c["name"]])
            continue
        setattr(obj, c["name"], datos[c["name"]])
    try:
        db.session.add(obj)
        db.session.flush()
        if config.get("post_save"):
            config["post_save"](obj)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("No se pudo guardar: valor duplicado o dato relacionado inválido.", "danger")
        return None, False
    return obj, True


@bp_web.route("/gestion/<modulo>/nuevo", methods=["GET", "POST"])
@login_required
def nuevo(modulo):
    config, resp = _modulo_o_redirect(modulo)
    if resp:
        return resp
    if request.method == "POST":
        _, ok = _guardar(modulo, config, None)
        if ok:
            flash("Registro creado correctamente.", "success")
            return redirect(url_for("web.lista", modulo=modulo))
        return _render_form(modulo, config, None, request.form)
    valores = {c["name"]: c.get("default") for c in config["campos"]}
    return _render_form(modulo, config, None, valores)


@bp_web.route("/gestion/<modulo>/<int:id>/editar", methods=["GET", "POST"])
@login_required
def editar(modulo, id):
    config, resp = _modulo_o_redirect(modulo)
    if resp:
        return resp
    obj = config["modelo"].query.get(id)
    if not obj:
        flash("El registro no existe.", "danger")
        return redirect(url_for("web.lista", modulo=modulo))
    if request.method == "POST":
        _, ok = _guardar(modulo, config, obj)
        if ok:
            flash("Registro actualizado correctamente.", "success")
            return redirect(url_for("web.lista", modulo=modulo))
        return _render_form(modulo, config, obj, request.form)
    valores = {c["name"]: getattr(obj, c["name"], None) for c in config["campos"] if c["tipo"] != "password"}
    return _render_form(modulo, config, obj, valores)


@bp_web.route("/gestion/<modulo>/<int:id>/eliminar", methods=["POST"])
@login_required
def eliminar(modulo, id):
    config, resp = _modulo_o_redirect(modulo)
    if resp:
        return resp
    obj = config["modelo"].query.get(id)
    if not obj:
        flash("El registro no existe.", "danger")
    else:
        try:
            db.session.delete(obj)
            db.session.commit()
            flash("Registro eliminado.", "success")
        except IntegrityError:
            db.session.rollback()
            flash("No se puede eliminar: tiene registros relacionados.", "danger")
    return redirect(url_for("web.lista", modulo=modulo))
