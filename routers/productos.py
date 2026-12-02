from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import sqlite3
import seguridad
from database import transaccion

router = APIRouter(prefix="/productos", tags=["Productos"])


class ProductoEntrada(BaseModel):
    nombre: str
    precio: float
    stock: int

    categoria_id: int | None = None


@router.get("")
def listar_productos():
    with transaccion() as conexion:
        return [dict(fila) for fila in conexion.execute("SELECT * FROM productos ORDER BY id")]


def buscar_producto(conexion, producto_id):
    fila = conexion.execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    if fila is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return dict(fila)


@router.get("/{producto_id}")
def obtener_producto(producto_id: int):
    with transaccion() as conexion:
        return buscar_producto(conexion, producto_id)


@router.post("", status_code=201)
def crear_producto(datos: ProductoEntrada,
                       usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    try:
        with transaccion() as conexion:
            cursor = conexion.execute(
                "INSERT INTO productos (nombre, precio, stock, categoria_id) VALUES (?, ?, ?, ?)",
                (datos.nombre, datos.precio, datos.stock, datos.categoria_id),
            )
            nuevo = buscar_producto(conexion, cursor.lastrowid)
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=400, detail="La categoría indicada no existe") from error
    return {"producto": nuevo, "creado_por": usuario["username"]}


@router.put("/{producto_id}")
def actualizar_producto(producto_id: int, datos: ProductoEntrada,
                            usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    try:
        with transaccion() as conexion:
            cursor = conexion.execute(
                "UPDATE productos SET nombre = ?, precio = ?, stock = ?, categoria_id = ? WHERE id = ?",
                (datos.nombre, datos.precio, datos.stock, datos.categoria_id, producto_id),
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Producto no encontrado")
            return {"producto": buscar_producto(conexion, producto_id)}
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=400, detail="La categoría indicada no existe") from error


@router.delete("/{producto_id}")
def eliminar_producto(producto_id: int, admin: dict = Depends(seguridad.requerir_admin)):
    with transaccion() as conexion:
        cursor = conexion.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"mensaje": "Producto eliminado"}
