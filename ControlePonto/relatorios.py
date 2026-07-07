import sqlite3
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Table

def gerar_excel():

    conn = sqlite3.connect("dados/ponto.db")

    df = pd.read_sql_query(
        "SELECT * FROM ponto",
        conn
    )

    df.to_excel(
        "relatorios/controle_ponto.xlsx",
        index=False
    )

    conn.close()


def gerar_pdf():

    conn = sqlite3.connect("dados/ponto.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT funcionario,data,entrada,saida
    FROM ponto
    """)

    dados = cursor.fetchall()

    tabela = [
        ["Funcionário", "Data", "Entrada", "Saída"]
    ]

    for linha in dados:
        tabela.append(list(linha))

    pdf = SimpleDocTemplate(
        "relatorios/controle_ponto.pdf"
    )

    elementos = []

    t = Table(tabela)
    elementos.append(t)

    pdf.build(elementos)

    conn.close()