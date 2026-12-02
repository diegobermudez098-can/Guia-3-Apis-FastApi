from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3

RUTA = Path(__file__).with_name("tienda.db")


def obtener_conexion():
    conexion = sqlite3.connect(RUTA, check_same_thread=False)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


@contextmanager
def transaccion():
    with closing(obtener_conexion()) as conexion, conexion:
        yield conexion


def crear_tablas():
    with transaccion() as conexion:
        conexion.executescript("""
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                descripcion TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                precio REAL NOT NULL,
                stock INTEGER NOT NULL,
                categoria_id INTEGER REFERENCES categorias(id) ON DELETE RESTRICT
            );
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                password TEXT NOT NULL,
                rol TEXT NOT NULL CHECK (rol IN ('admin', 'cliente'))
            );
        """)
