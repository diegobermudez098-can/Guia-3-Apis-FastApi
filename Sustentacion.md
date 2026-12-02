# Sustentación · Guía 5

- **0:00–1:00.** Muestra el antes y después de la Guía 3. Los tres productos nuevos se perdían porque estaban en una lista del proceso.
- **1:00–2:00.** Abre `database.py`. Explica las tablas y la llave foránea de productos a categorías. SQLite comprueba la relación con `PRAGMA foreign_keys = ON`.
- **2:00–3:15.** Explica `SELECT * FROM productos WHERE categoria_id = ? ORDER BY id`. La sentencia y el valor del ID se envían por separado. Las filas se convierten a diccionarios para construir la respuesta JSON.
- **3:15–4:15.** Demuestra una lectura pública, el 401 de una escritura sin token, el 403 de un borrado como cliente y el 400 al borrar una categoría que tiene productos.
- **4:15–5:00.** Muestra el mismo ID de producto después del reinicio. Una transacción exitosa confirma la escritura y cierra la conexión.
