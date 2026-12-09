from functools import wraps

from flask import flash, jsonify, redirect, request, session, url_for

from app.models import Usuario


def usuario_actual():
    uid = session.get("user_id")
    if not uid:
        return None
    usuario = Usuario.query.get(uid)
    if not usuario or not usuario.activo:
        session.clear()
        return None
    return usuario


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not usuario_actual():
            flash("Debes iniciar sesión para continuar.", "warning")
            return redirect(url_for("web.login"))
        return f(*args, **kwargs)

    return wrapper


def roles_required(*roles):
    """Permite el acceso solo a usuarios cuyo rol esté en `roles`."""

    def decorador(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            usuario = usuario_actual()
            if not usuario:
                flash("Debes iniciar sesión para continuar.", "warning")
                return redirect(url_for("web.login"))
            if usuario.rol.nombre not in roles:
                flash("No tienes permiso para acceder a esa sección.", "danger")
                return redirect(url_for("web.inicio"))
            return f(*args, **kwargs)

        return wrapper

    return decorador


# ---------- Protección de la API JSON ----------
TODOS = ("admin", "medico", "recepcionista")
LECTURA = ("GET", "HEAD", "OPTIONS")

# Roles permitidos por blueprint: (para lectura, para escritura)
PERMISOS_API = {
    "especialidades": (TODOS, ("admin",)),
    "consultorios": (TODOS, ("admin",)),
    "medicos": (TODOS, ("admin",)),
    "pacientes": (TODOS, ("admin", "recepcionista")),
    "citas": (TODOS, TODOS),
    "atenciones": (("admin", "medico"), ("admin", "medico")),
    "estadisticas": (("admin",), ("admin",)),
}

# Rutas de auth que no exigen sesión
RUTAS_PUBLICAS = {"auth.login"}
# Rutas de auth reservadas al administrador
RUTAS_AUTH_ADMIN = {"auth.get_roles", "auth.create_rol", "auth.get_usuarios", "auth.register"}


def proteger_api():
    """before_request: exige sesión y rol adecuado en los endpoints JSON."""
    blueprint = request.blueprint
    endpoint = request.endpoint
    if blueprint not in PERMISOS_API and blueprint != "auth":
        return None  # home, panel y web tienen su propia lógica
    if endpoint in RUTAS_PUBLICAS:
        return validar_json()

    usuario = usuario_actual()
    if not usuario:
        return jsonify({"error": "No autenticado. Inicie sesión en /auth/login"}), 401

    if blueprint == "auth":
        permitidos = ("admin",) if endpoint in RUTAS_AUTH_ADMIN else TODOS
    else:
        lectura, escritura = PERMISOS_API[blueprint]
        permitidos = lectura if request.method in LECTURA else escritura

    if usuario.rol.nombre not in permitidos:
        return jsonify({"error": "No tiene permiso para esta operación"}), 403
    return validar_json()


def validar_json():
    if request.method not in ("POST", "PUT") or request.endpoint == "auth.logout":
        return None
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Envie un objeto JSON valido"}), 400
    for campo, valor in data.items():
        if campo.endswith("_id") and not (campo == "usuario_id" and valor is None):
            if isinstance(valor, bool) or not str(valor).isdigit() or int(valor) < 1:
                return jsonify({"error": f"{campo} debe ser un entero positivo"}), 400
        if campo in {
            "nombre",
            "descripcion",
            "ci",
            "telefono",
            "fecha_nacimiento",
            "codigo",
            "piso",
            "equipamiento",
            "matricula",
            "horario",
            "fecha",
            "hora",
            "motivo",
            "diagnostico",
            "receta",
            "email",
            "password",
        }:
            if not isinstance(valor, str) or not valor.strip():
                return jsonify({"error": f"{campo} debe ser texto no vacio"}), 400
        if campo in {"activo", "activa"} and not isinstance(valor, bool):
            return jsonify({"error": f"{campo} debe ser booleano"}), 400
        if campo == "estado" and valor not in ("programada", "atendida", "cancelada"):
            return jsonify({"error": "Estado de cita invalido"}), 400
    return None