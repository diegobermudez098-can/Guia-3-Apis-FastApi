from contextlib import closing
from pathlib import Path
import sqlite3

ruta = Path(__file__).with_name("taller.db")

with closing(sqlite3.connect(ruta)) as conexion, conexion:
    conexion.row_factory = sqlite3.Row
    # Crear la tabla y restablecer sus datos de demostración.
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            edad INTEGER,
            promedio REAL
        )
    """)
    conexion.execute("DELETE FROM estudiantes")
    cursor = conexion.execute(
        "INSERT INTO estudiantes (nombre, edad, promedio) VALUES (?, ?, ?)",
        ("Laura", 21, 4.2),
    )
    laura_id = cursor.lastrowid
    conexion.executemany(
        "INSERT INTO estudiantes (nombre, edad, promedio) VALUES (?, ?, ?)",
        [("Andrés", 24, 4.7), ("Sofía", 19, 4.5), ("Nicolás", 22, 4.0)],
    )
    conexion.commit()

    # fetchall devuelve varias filas. sqlite3.Row permite acceder por nombre.
    for consulta in (
        "SELECT * FROM estudiantes",
        "SELECT * FROM estudiantes WHERE edad > 20",
        "SELECT * FROM estudiantes ORDER BY promedio DESC LIMIT 3",
    ):
        print(consulta, [dict(fila) for fila in conexion.execute(consulta).fetchall()])

    # fetchone devuelve una fila o None.
    fila = conexion.execute("SELECT * FROM estudiantes WHERE id = ?", (laura_id,)).fetchone()
    print("Nombre:", fila["nombre"])

    cursor = conexion.execute("UPDATE estudiantes SET promedio = ? WHERE id = ?", (4.8, laura_id))
    print("Filas actualizadas:", cursor.rowcount)
    cursor = conexion.execute("DELETE FROM estudiantes WHERE id = ?", (laura_id,))
    print("Filas eliminadas:", cursor.rowcount)

    # Los apóstrofos en el nombre se tratan como datos.
    nombre = "D'Angelo"
    conexion.execute(
        "INSERT INTO estudiantes (nombre, edad, promedio) VALUES (?, ?, ?)", (nombre, 23, 4.4)
    )
    fila = conexion.execute("SELECT * FROM estudiantes WHERE nombre = ?", (nombre,)).fetchone()
    print("Búsqueda parametrizada:", dict(fila))
    conexion.commit()
