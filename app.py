import os
import psycopg2
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

DATABASE_URL = os.getenv("DATABASE_URL")

def conectar():
    return psycopg2.connect(DATABASE_URL)

def criar_tabelas():

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clientes(
        id SERIAL PRIMARY KEY,
        nome VARCHAR(100),
        telefone VARCHAR(20),
        veiculo VARCHAR(100)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reformas(
        id SERIAL PRIMARY KEY,
        cliente_id INTEGER REFERENCES clientes(id),
        medida VARCHAR(20),
        marca VARCHAR(50),
        servico VARCHAR(100),
        valor NUMERIC,
        status VARCHAR(50),
        data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vendas(
        id SERIAL PRIMARY KEY,
        cliente VARCHAR(100),
        produto VARCHAR(100),
        quantidade INTEGER,
        valor NUMERIC,
        data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

criar_tabelas()

@app.route("/")
def dashboard():

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM clientes")
    clientes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM reformas WHERE status='Em andamento'")
    reformas = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(valor) FROM vendas")
    vendas = cursor.fetchone()[0]

    conn.close()

    return render_template("dashboard.html",
                           clientes=clientes,
                           reformas=reformas,
                           vendas=vendas)

@app.route("/clientes")
def clientes():

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM clientes")

    dados = cursor.fetchall()

    conn.close()

    return render_template("clientes.html", clientes=dados)

@app.route("/novo_cliente", methods=["GET","POST"])
def novo_cliente():

    if request.method == "POST":

        nome = request.form["nome"]
        telefone = request.form["telefone"]
        veiculo = request.form["veiculo"]

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO clientes(nome,telefone,veiculo)
        VALUES(%s,%s,%s)
        """,(nome,telefone,veiculo))

        conn.commit()
        conn.close()

        return redirect("/clientes")

    return render_template("novo_cliente.html")

@app.route("/reformas")
def reformas():

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT r.id,c.nome,r.medida,r.marca,r.servico,r.valor,r.status
    FROM reformas r
    JOIN clientes c ON c.id=r.cliente_id
    """)

    dados = cursor.fetchall()

    conn.close()

    return render_template("reformas.html", reformas=dados)

@app.route("/nova_reforma", methods=["GET","POST"])
def nova_reforma():

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()

    if request.method == "POST":

        cliente = request.form["cliente"]
        medida = request.form["medida"]
        marca = request.form["marca"]
        servico = request.form["servico"]
        valor = request.form["valor"]

        cursor.execute("""
        INSERT INTO reformas(cliente_id,medida,marca,servico,valor,status)
        VALUES(%s,%s,%s,%s,%s,'Em andamento')
        """,(cliente,medida,marca,servico,valor))

        conn.commit()

        return redirect("/reformas")

    return render_template("nova_reforma.html",clientes=clientes)

@app.route("/vendas")
def vendas():

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM vendas")

    dados = cursor.fetchall()

    conn.close()

    return render_template("vendas.html",vendas=dados)

@app.route("/nova_venda", methods=["GET","POST"])
def nova_venda():

    if request.method == "POST":

        cliente = request.form["cliente"]
        produto = request.form["produto"]
        quantidade = request.form["quantidade"]
        valor = request.form["valor"]

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO vendas(cliente,produto,quantidade,valor)
        VALUES(%s,%s,%s,%s)
        """,(cliente,produto,quantidade,valor))

        conn.commit()
        conn.close()

        return redirect("/vendas")

    return render_template("nova_venda.html")

if __name__ == "__main__":
    app.run(debug=True)