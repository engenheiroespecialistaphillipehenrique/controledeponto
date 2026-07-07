import sqlite3
import os

os.makedirs("dados", exist_ok=True)

def conectar():
    return sqlite3.connect("dados/ponto.db")

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ponto(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        funcionario TEXT,
        data TEXT,
        entrada TEXT,
        saida TEXT
    )
    """)

    conn.commit()
    conn.close()

criar_tabela()