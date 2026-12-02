from contextlib import asynccontextmanager
from database import crear_tablas
import seguridad
from fastapi import FastAPI
from routers import auth, productos, categorias

@asynccontextmanager
async def inicio(app):
    crear_tablas()
    seguridad.sembrar_usuarios()
    yield


app = FastAPI(title="API Tienda - Guía 5 (SQLite)", lifespan=inicio)

app.include_router(auth.router)
app.include_router(productos.router)
app.include_router(categorias.router)
