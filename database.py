import sqlite3
import os

# Nombre del archivo SQLite dentro del proyecto
DB_NAME = "finanzas.db"


def conectar():
    """Retorna la conexión con la base de datos."""
    return sqlite3.connect(DB_NAME)


def inicializar_db():
    """Crea la tabla si no existe."""
    con = conectar()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transacciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            monto REAL NOT NULL,
            fecha TEXT NOT NULL,
            fuente TEXT,
            categoria TEXT
        )
    """)

    con.commit()
    con.close()


def guardar_transaccion(tipo, descripcion, monto, fecha, fuente=None, categoria=None):
    con = conectar()
    cur = con.cursor()

    cur.execute("""
        INSERT INTO transacciones (tipo, descripcion, monto, fecha, fuente, categoria)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (tipo, descripcion, monto, fecha, fuente, categoria))

    con.commit()
    con.close()


def obtener_transacciones():
    con = conectar()
    cur = con.cursor()

    cur.execute("""
        SELECT id, tipo, descripcion, monto, fecha, fuente, categoria
        FROM transacciones
        ORDER BY id DESC
    """)

    filas = cur.fetchall()
    con.close()

    # Convertir a diccionarios
    transacciones = []
    for f in filas:
        transacciones.append({
            "id": f[0],
            "tipo": f[1],
            "descripcion": f[2],
            "monto": f[3],
            "fecha": f[4],
            "fuente": f[5],
            "categoria": f[6],
        })
    return transacciones


def eliminar_transaccion(id_):
    con = conectar()
    cur = con.cursor()
    cur.execute("DELETE FROM transacciones WHERE id = ?", (id_,))
    con.commit()
    con.close()
