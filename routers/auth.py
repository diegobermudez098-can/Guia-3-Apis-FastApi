from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
import sqlite3
import seguridad
from database import transaccion

router = APIRouter(prefix="/auth", tags=["Autenticacion"])


class UsuarioRegistro(BaseModel):
    username: str
    nombre: str
    password: str


# LOGIN: recibe un formulario usuario/contrasena y devuelve el token
@router.post("/login")
def login(datos: OAuth2PasswordRequestForm = Depends()):
    usuario = seguridad.buscar_usuario(datos.username)
    if usuario is None or not seguridad.verificar_password(datos.password, usuario["password"]):
        raise HTTPException(status_code=401, detail="Usuario o contrasena incorrectos")
    token = seguridad.crear_token(usuario["username"])
    return {"access_token": token, "token_type": "bearer"}


# REGISTRO: crea usuarios con rol cliente y contrasena hasheada
@router.post("/registro", status_code=201)
def registro(datos: UsuarioRegistro):
    if not 1 <= len(datos.password.encode()) <= 72:
        raise HTTPException(status_code=400, detail="La contraseña debe tener entre 1 y 72 bytes")
    nuevo = {
        "username": datos.username,
        "nombre": datos.nombre,
        "password": seguridad.hashear_password(datos.password),
        "rol": "cliente",
    }
    try:
        with transaccion() as conexion:
            conexion.execute(
                "INSERT INTO usuarios (username, nombre, password, rol) VALUES (?, ?, ?, ?)",
                (nuevo["username"], nuevo["nombre"], nuevo["password"], nuevo["rol"]),
            )
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=400, detail="El usuario ya existe") from error
    return {"mensaje": "Usuario registrado", "username": nuevo["username"], "rol": nuevo["rol"]}


# QUIEN SOY: endpoint protegido de ejemplo
@router.get("/yo")
def quien_soy(usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    return {"username": usuario["username"], "rol": usuario["rol"]}
