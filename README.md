# Guía 5 · Tienda FastAPI con SQLite

Migración del proyecto de la Guía 3. Requiere Python 3.10 o superior.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app
```

Abre [Swagger UI](http://127.0.0.1:8000/docs). Al iniciar se crea `tienda.db` con las tablas productos, categorías y usuarios. En **Authorize**, usa `admin@tienda.com` / `admin123` o `ana` / `ana123`. Son cuentas del entorno de práctica. Si reinicias el servidor, vuelve a iniciar sesión. Para conservar la validez del token entre reinicios, define `TIENDA_JWT_SECRET` en el entorno.

## Prueba en Swagger

1. Haz una consulta GET sin iniciar sesión. Intenta un POST para comprobar el 401.
2. Autorízate como cliente. Crea una categoría y usa su ID al crear un producto, por ejemplo `{"nombre":"Libreta","precio":12000,"stock":8,"categoria_id":1}`. Consulta el producto por ID, actualízalo y consulta también `GET /categorias/{id}/productos`.
3. Intenta borrar como cliente para obtener 403. Como admin, intenta borrar una categoría que tenga productos para obtener 400. Consulta un ID inexistente para obtener 404.
4. Para la prueba de persistencia, muestra el producto en Swagger, detén Uvicorn con Ctrl+C, vuelve a iniciarlo y consulta el mismo ID. Después prueba el borrado como administrador.
5. Para el taller, ejecuta `python taller/taller_sql.py`.

Para la sustentación, explica cómo `WHERE categoria_id = ?` recibe el ID por separado, cómo la llave foránea conserva la relación y cuándo se confirma una escritura.
