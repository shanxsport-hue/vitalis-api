# VitalisAPI — Sistema de Gestión Clínica y Citas Médicas

API REST y panel administrativo desarrollados con **Python** y **Flask** (patrón *Application Factory* y *Blueprints*), **SQLAlchemy**, **Flask-Migrate**, **SQLite** y **Bootstrap**, como proyecto del curso **Tecnologías Emergentes II (TEM-742)**[cite: 15, 16, 26].

---

## Características principales

* **Arquitectura modular:** Patrón *Application Factory* (`create_app()`) y separación por *Blueprints* (`auth`, `especialidades`, `consultorios`, `pacientes`, `medicos`, `citas`, `atenciones`, `estadisticas` y `panel`)[cite: 26].
* **Modelo relacional de 8 tablas:** `roles`, `usuarios`, `especialidades`, `consultorios`, `medicos`, `pacientes`, `citas` y `atenciones` con claves foráneas y relaciones definidas[cite: 26].
* **Operaciones CRUD en JSON:** Endpoints `GET`, `POST`, `PUT` y `DELETE` con serialización (`to_dict()`) y códigos de estado HTTP (`200`, `201`, `400`, `401`, `403`, `404`)[cite: 15, 20, 21, 22, 23, 24].
* **Autenticación y roles:** Registro de roles, alta de usuarios con contraseña cifrada (`werkzeug.security`) e inicio de sesión[cite: 26].
* **Estadísticas y panel web:** Resumen de métricas en JSON (`/estadisticas/resumen`) y vista administrativa con Bootstrap (`/panel/`)[cite: 26].

---

## Estructura del proyecto

```text
vitalis-api/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── blueprints/
│   │   ├── atenciones.py
│   │   ├── auth.py
│   │   ├── citas.py
│   │   ├── consultorios.py
│   │   ├── especialidades.py
│   │   ├── estadisticas.py
│   │   ├── medicos.py
│   │   ├── pacientes.py
│   │   └── panel.py
│   └── templates/
│       ├── base.html
│       └── panel/
│           └── index.html
├── instance/
│   └── vitalis.sqlite
├── migrations/
├── .gitignore
├── requirements.txt
└── run.py