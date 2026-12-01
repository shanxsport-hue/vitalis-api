# VitalisAPI — Sistema de Gestión Clínica y Citas Médicas

API REST y aplicación web administrativa con **Python**, **Flask** (patrón *Application Factory* y *Blueprints*), **SQLAlchemy**, **Flask-Migrate**, **SQLite** y **Bootstrap 5**.
Proyecto del curso **Tecnologías Emergentes II (TEM-742)**, II-2026.

## Cumplimiento de requisitos

1. **Patrón de diseño:** Application Factory (`create_app()` en `app/__init__.py`) y Blueprints por módulo.
2. **Autenticación con roles:** login web con sesión (`/login`), roles `admin`, `medico` y `recepcionista`, y decoradores `login_required` / `roles_required` (`app/auth_utils.py`).
3. **Panel administrativo** (`/panel/`, solo admin): totales, citas por estado, tasa de atención, citas por especialidad, top médicos y citas por mes.
4. **Base de datos relacional:** 8 tablas (`roles`, `usuarios`, `especialidades`, `consultorios`, `medicos`, `pacientes`, `citas`, `atenciones`) con claves foráneas activadas.
5. **CRUD:** API JSON (GET/POST/PUT/DELETE) y pantallas web de gestión (`/gestion/<modulo>/`) para todos los módulos.
6. **Interfaz con Bootstrap 5:** login, menú por rol, listados, formularios y dashboard.

## Ejecución

```bash
python -m venv venv
venv\Scripts\activate            # Windows  (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
python run.py
```

Abrir http://127.0.0.1:5000/login

Al iniciar por primera vez se crean los roles y un usuario administrador:

| Email | Contraseña | Rol |
|-------|-----------|-----|
| admin@vitalis.com | admin123 | admin |

Desde **Usuarios** (como admin) se pueden crear usuarios médico y recepcionista.

## Permisos por rol

| Módulo | admin | recepcionista | médico |
|--------|:-----:|:-------------:|:------:|
| Dashboard / Usuarios / Roles / Especialidades / Consultorios / Médicos | ✔ | | |
| Pacientes | ✔ | ✔ | |
| Citas | ✔ | ✔ | ✔ |
| Atenciones | ✔ | | ✔ |

## Estructura

```text
vitalis-api/
├── app/
│   ├── __init__.py          # Application Factory
│   ├── auth_utils.py        # login_required / roles_required
│   ├── seed.py              # roles y admin iniciales
│   ├── models.py
│   ├── blueprints/          # API JSON (especialidades, consultorios, pacientes,
│   │                        #  medicos, citas, atenciones, auth, estadisticas)
│   │                        # + web.py (login y CRUD web) y panel.py (dashboard)
│   └── templates/           # base, login, gestion/, panel/
├── migrations/
├── requirements.txt
└── run.py
```

## API JSON (autenticada por sesión)

Todos los endpoints JSON exigen iniciar sesión primero. Con Thunder Client la cookie de sesión se guarda sola.

1. `POST /auth/login` con `{"email": "admin@vitalis.com", "password": "admin123"}`
2. Usar los demás endpoints con esa sesión. Sin sesión responden `401`; con un rol sin permiso, `403`.
3. `POST /auth/logout` cierra la sesión y `GET /auth/me` muestra el usuario actual.

| Endpoint | Lectura (GET) | Escritura (POST/PUT/DELETE) |
|----------|---------------|-----------------------------|
| `/especialidades`, `/consultorios`, `/medicos` | todos los roles | admin |
| `/pacientes` | todos los roles | admin, recepcionista |
| `/citas` | todos los roles | todos los roles |
| `/atenciones` | admin, médico | admin, médico |
| `/estadisticas/resumen` | admin | admin |
| `/auth/roles`, `/auth/usuarios`, `/auth/register` | admin | admin |
| `/auth/login` | público | público |

Rutas: `/especialidades`, `/consultorios`, `/pacientes`, `/medicos`, `/citas`, `/atenciones` (GET, POST, PUT, DELETE),
`/auth/roles`, `/auth/register`, `/auth/login`, `/auth/logout`, `/auth/me`, `/auth/usuarios`, `/estadisticas/resumen`.
