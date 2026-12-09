# VitalisAPI — TEM-742
Sistema académico de gestión clínica. Flask Application Factory, SQLite, SQLAlchemy, Bootstrap y API REST con sesiones y roles. No utilizar datos clínicos reales.

## Ejecutar en Windows (PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
```
Abrir http://127.0.0.1:5000/login. Una base nueva local crea el administrador de demostración `admin@vitalis.com` con contraseña `admin123` (solo desarrollo). Para personalizar antes del primer arranque, definir `$env:ADMIN_PASSWORD` y `$env:SECRET_KEY`. Las variables no se cargan automáticamente desde `.env.example`. Una base existente conserva sus usuarios y contraseñas.

## Guía REST y pruebas
- GET `/` devuelve bienvenida; GET `/health` devuelve estado.
- Iniciar sesión POST `/auth/login` con email y password. Mantener la cookie de sesión.
- Los módulos clínicos admiten GET y POST en la colección, GET/PUT/DELETE por ID, con o sin barra final.
- Importar `pruebas/VitalisAPI.postman_collection.json` en Postman o Thunder Client (si la versión permite importar Postman). Configurar password y, si el cliente no ejecuta scripts de Postman, copiar el ID del POST a `pacienteId` manualmente. Ejecutar en orden, con una base de prueba.
- `python -m unittest discover -s tests -v` ejecuta pruebas aisladas en SQLite en memoria.
- `database/schema.sql` documenta las ocho tablas; la aplicación genera automáticamente su base local. No ejecutar el SQL encima de una base existente.

## Render
Crear Web Service o Blueprint desde GitHub. Build: `pip install -r requirements.txt`. Start: `gunicorn --workers 1 --bind 0.0.0.0:$PORT run:app`. Health: `/health`. Variables: `SECRET_KEY` aleatoria, `ADMIN_EMAIL`, `ADMIN_PASSWORD` segura. El plan gratuito no garantiza persistencia de SQLite. No subir la base local ni secretos. Las capturas previas usan credenciales de demo: no reutilizarlas en Internet.

## Copiar a tu repositorio original
Descomprimir el ZIP, copiar el contenido de la carpeta `vitalis-api` sobre la carpeta original y aceptar reemplazar. Conservar `.git`, `venv` e `instance` locales. Si `instance` estaba versionada, ejecutar `git rm -r --cached instance` para retirarla del índice sin borrar la copia local. Revisar `git status` antes de subir. Eliminar una base del historial requiere una operación adicional; no publicar datos sensibles.
