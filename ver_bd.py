import sqlite3

con = sqlite3.connect("instance/vitalis.sqlite")

tablas = con.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name != 'alembic_version' ORDER BY name"
).fetchall()

print(f"Tablas en la base de datos: {len(tablas)}\n")
for (nombre,) in tablas:
    total = con.execute(f"SELECT COUNT(*) FROM {nombre}").fetchone()[0]
    columnas = [c[1] for c in con.execute(f"PRAGMA table_info({nombre})")]
    print(f"{nombre} ({total} registros)")
    print(f"   columnas: {', '.join(columnas)}")