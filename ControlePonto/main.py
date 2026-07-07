from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sqlite3
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Table
from datetime import datetime
import os

# ==========================
# Pastas
# ==========================
os.makedirs("dados", exist_ok=True)
os.makedirs("relatorios", exist_ok=True)

# ==========================
# Banco de Dados
# ==========================
conn = sqlite3.connect("dados/ponto.db")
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

# ==========================
# Janela
# ==========================
janela = Tk()
janela.title("Controle de Ponto")
janela.geometry("800x550")

# Ícone
try:
    janela.iconbitmap("imagens/icone.ico")
except:
    pass

# Logo
try:
    img = Image.open("imagens/logo.png")
    img = img.resize((120, 120))
    logo = ImageTk.PhotoImage(img)

    Label(janela, image=logo).pack(pady=10)

except:
    Label(
        janela,
        text="CONTROLE DE PONTO",
        font=("Arial", 18, "bold")
    ).pack(pady=20)

# ==========================
# Funcionário
# ==========================
Label(
    janela,
    text="Nome do Funcionário:"
).pack()

entry_nome = Entry(
    janela,
    width=40,
    font=("Arial", 12)
)

entry_nome.pack(pady=5)

# ==========================
# Tabela
# ==========================
tabela = ttk.Treeview(
    janela,
    columns=(
        "id",
        "funcionario",
        "data",
        "entrada",
        "saida"
    ),
    show="headings",
    height=12
)

tabela.heading("id", text="ID")
tabela.heading("funcionario", text="Funcionário")
tabela.heading("data", text="Data")
tabela.heading("entrada", text="Entrada")
tabela.heading("saida", text="Saída")

tabela.column("id", width=50)
tabela.column("funcionario", width=250)
tabela.column("data", width=120)
tabela.column("entrada", width=120)
tabela.column("saida", width=120)

tabela.pack(pady=15)


# ==========================
# Atualizar tabela
# ==========================
def listar():

    for item in tabela.get_children():
        tabela.delete(item)

    conn = sqlite3.connect("dados/ponto.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ponto")
    dados = cursor.fetchall()

    for linha in dados:
        tabela.insert("", END, values=linha)

    conn.close()


# ==========================
# Registrar Entrada
# ==========================
def registrar_entrada():

    nome = entry_nome.get().strip()

    if nome == "":
        messagebox.showwarning(
            "Aviso",
            "Digite o nome do funcionário."
        )
        return

    agora = datetime.now()

    data = agora.strftime("%d/%m/%Y")
    hora = agora.strftime("%H:%M:%S")

    conn = sqlite3.connect("dados/ponto.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO ponto
    (funcionario,data,entrada,saida)
    VALUES (?,?,?,?)
    """, (
        nome,
        data,
        hora,
        ""
    ))

    conn.commit()
    conn.close()

    entry_nome.delete(0, END)
    listar()

    messagebox.showinfo(
        "Sucesso",
        "Entrada registrada."
    )


# ==========================
# Registrar Saída
# ==========================
def registrar_saida():

    item = tabela.focus()

    if item == "":
        messagebox.showwarning(
            "Aviso",
            "Selecione um registro."
        )
        return

    valores = tabela.item(item)

    id_registro = valores["values"][0]

    hora = datetime.now().strftime("%H:%M:%S")

    conn = sqlite3.connect("dados/ponto.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE ponto
    SET saida=?
    WHERE id=?
    """, (
        hora,
        id_registro
    ))

    conn.commit()
    conn.close()

    listar()

    messagebox.showinfo(
        "Sucesso",
        "Saída registrada."
    )


# ==========================
# Excel
# ==========================
def gerar_excel():

    conn = sqlite3.connect("dados/ponto.db")

    df = pd.read_sql_query(
        "SELECT * FROM ponto",
        conn
    )

    arquivo = "relatorios/controle_ponto.xlsx"

    df.to_excel(
        arquivo,
        index=False
    )

    conn.close()

    messagebox.showinfo(
        "Sucesso",
        f"Arquivo salvo:\n{arquivo}"
    )


# ==========================
# PDF
# ==========================
def gerar_pdf():

    conn = sqlite3.connect("dados/ponto.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT funcionario,data,entrada,saida
    FROM ponto
    """)

    dados = cursor.fetchall()

    tabela_pdf = [
        ["Funcionário", "Data", "Entrada", "Saída"]
    ]

    for linha in dados:
        tabela_pdf.append(list(linha))

    arquivo = "relatorios/controle_ponto.pdf"

    pdf = SimpleDocTemplate(arquivo)

    elementos = []
    elementos.append(Table(tabela_pdf))

    pdf.build(elementos)

    conn.close()

    messagebox.showinfo(
        "Sucesso",
        f"Arquivo salvo:\n{arquivo}"
    )


# ==========================
# Botões
# ==========================
frame = Frame(janela)
frame.pack()

Button(
    frame,
    text="Registrar Entrada",
    width=18,
    command=registrar_entrada
).grid(row=0, column=0, padx=5)

Button(
    frame,
    text="Registrar Saída",
    width=18,
    command=registrar_saida
).grid(row=0, column=1, padx=5)

Button(
    frame,
    text="Gerar Excel",
    width=18,
    command=gerar_excel
).grid(row=0, column=2, padx=5)

Button(
    frame,
    text="Gerar PDF",
    width=18,
    command=gerar_pdf
).grid(row=0, column=3, padx=5)

listar()

janela.mainloop()