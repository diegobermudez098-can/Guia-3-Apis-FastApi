from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import sqlite3
import seguridad
from database import transaccion

router = APIRouter(prefix="/categorias", tags=["Categorias"])


class CategoriaEntrada(BaseModel):
    nombre: str
    descripcion: str



@router.get("")
def listar_categorias():
    with transaccion() as conexion:
        return [dict(fila) for fila in conexion.execute("SELECT * FROM categorias ORDER BY id")]


def buscar_categoria(conexion, categoria_id):
    fila = conexion.execute("SELECT * FROM categorias WHERE id = ?", (categoria_id,)).fetchone()
    if fila is None:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return dict(fila)


@router.get("/{categoria_id}")
def obtener_categoria(categoria_id: int):
    with transaccion() as conexion:
        return buscar_categoria(conexion, categoria_id)


@router.post("", status_code=201)
def crear_categoria(datos: CategoriaEntrada,
                       usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    try:
        with transaccion() as conexion:
            cursor = conexion.execute(
                "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)",
                (datos.nombre, datos.descripcion),
            )
            nuevo = buscar_categoria(conexion, cursor.lastrowid)
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=400, detail="Ya existe una categoría con ese nombre") from error
    return {"categoria": nuevo, "creado_por": usuario["username"]}


@router.put("/{categoria_id}")
def actualizar_categoria(categoria_id: int, datos: CategoriaEntrada,
                            usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    try:
        with transaccion() as conexion:
            cursor = conexion.execute(
                "UPDATE categorias SET nombre = ?, descripcion = ? WHERE id = ?",
                (datos.nombre, datos.descripcion, categoria_id),
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Categoría no encontrada")
            return {"categoria": buscar_categoria(conexion, categoria_id)}
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=400, detail="Ya existe una categoría con ese nombre") from error


@router.delete("/{categoria_id}")
def eliminar_categoria(categoria_id: int, admin: dict = Depends(seguridad.requerir_admin)):
    try:
        with transaccion() as conexion:
            cursor = conexion.execute("DELETE FROM categorias WHERE id = ?", (categoria_id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Categoría no encontrada")
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=400, detail="La categoría tiene productos asociados") from error
    return {"mensaje": "Categoría eliminada"}


@router.get("/{categoria_id}/productos")
def listar_productos_de_categoria(categoria_id: int):
    with transaccion() as conexion:
        categoria = buscar_categoria(conexion, categoria_id)
        filas = conexion.execute(
            "SELECT * FROM productos WHERE categoria_id = ? ORDER BY id", (categoria_id,)
        )
        return {**categoria, "productos": [dict(fila) for fila in filas]}
