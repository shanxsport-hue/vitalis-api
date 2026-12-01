from functools import wraps

from flask import flash, redirect, session, url_for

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
