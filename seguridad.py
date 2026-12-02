from datetime import datetime, timedelta, timezone
import os
import secrets
import bcrypt
from database import transaccion
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

# Configuracion (en un proyecto real, la clave va en una variable de entorno)
SECRET_KEY = os.getenv("TIENDA_JWT_SECRET") or secrets.token_hex(32)
ALGORITMO = "HS256"
MINUTOS_EXPIRACION = 30


# Hashing de contrasenas
def hashear_password(password: str) -> str:
    hasheado = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return hasheado.decode()


def verificar_password(plano: str, hasheado: str) -> bool:
    return len(plano.encode()) <= 72 and bcrypt.checkpw(plano.encode(), hasheado.encode())


def sembrar_usuarios():
    with transaccion() as conexion:
        for username, nombre, password, rol in (
            ("admin@tienda.com", "Administrador", "admin123", "admin"),
            ("ana", "Ana Cliente", "ana123", "cliente"),
        ):
            if conexion.execute("SELECT 1 FROM usuarios WHERE username = ?", (username,)).fetchone() is None:
                conexion.execute(
                    "INSERT OR IGNORE INTO usuarios (username, nombre, password, rol) VALUES (?, ?, ?, ?)",
                    (username, nombre, hashear_password(password), rol),
                )


def buscar_usuario(username: str):
    with transaccion() as conexion:
        return conexion.execute("SELECT * FROM usuarios WHERE username = ?", (username,)).fetchone()


# Crear un token que guarda el usuario y su fecha de expiracion
def crear_token(username: str) -> str:
    expira = datetime.now(timezone.utc) + timedelta(minutes=MINUTOS_EXPIRACION)
    return jwt.encode({"sub": username, "exp": expira}, SECRET_KEY, algorithm=ALGORITMO)


# Le dice a FastAPI donde se obtiene el token (activa el boton Authorize en /docs)
oauth2_esquema = OAuth2PasswordBearer(tokenUrl="auth/login")


# Dependencia: valida el token y devuelve el usuario. Si falla -> 401
def obtener_usuario_actual(token: str = Depends(oauth2_esquema)):
    error = HTTPException(status_code=401, detail="Token invalido",
                          headers={"WWW-Authenticate": "Bearer"})
    try:
        datos = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITMO])
        username = datos.get("sub")
        if username is None:
            raise error
    except jwt.PyJWTError:
        raise error
    usuario = buscar_usuario(username)
    if usuario is None:
        raise error
    return usuario


# Dependencia: exige rol admin. Si no lo es -> 403
def requerir_admin(usuario: dict = Depends(obtener_usuario_actual)):
    if usuario["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Requiere rol de administrador")
    return usuario
