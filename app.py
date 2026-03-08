import os
import psycopg2
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")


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
        carro VARCHAR(100)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS servicos(
        id SERIAL PRIMARY KEY,
        cliente_id INTEGER REFERENCES clientes(id),
        servico VARCHAR(200),
        valor NUMERIC,
        data DATE
    )
    """)

    conn.commit()
    conn.close()


criar_tabelas()


@app.route("/")
def index():

    busca = request.args.get("busca")

    conn = conectar()
    cursor = conn.cursor()

    if busca:
        cursor.execute(
            "SELECT * FROM clientes WHERE nome ILIKE %s",
            ('%' + busca + '%',)
        )
    else:
        cursor.execute("SELECT * FROM clientes")

    clientes = cursor.fetchall()

    conn.close()

    return render_template("index.html", clientes=clientes)


@app.route("/novo_cliente", methods=["GET", "POST"])
def novo_cliente():

    if request.method == "POST":

        nome = request.form["nome"]
        telefone = request.form["telefone"]
        carro = request.form["carro"]

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO clientes(nome,telefone,carro)
        VALUES(%s,%s,%s)
        """, (nome, telefone, carro))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("novo_cliente.html")


@app.route("/cliente/<int:id>", methods=["GET", "POST"])
def cliente(id):

    conn = conectar()
    cursor = conn.cursor()

    if request.method == "POST":

        servico = request.form["servico"]
        valor = request.form["valor"]
        data = request.form["data"]

        cursor.execute("""
        INSERT INTO servicos(cliente_id,servico,valor,data)
        VALUES(%s,%s,%s,%s)
        """, (id, servico, valor, data))

        conn.commit()

    cursor.execute("SELECT * FROM clientes WHERE id=%s", (id,))
    cliente = cursor.fetchone()

    cursor.execute("SELECT * FROM servicos WHERE cliente_id=%s", (id,))
    servicos = cursor.fetchall()

    conn.close()

    return render_template("cliente.html", cliente=cliente, servicos=servicos)


if __name__ == "__main__":
    app.run(debug=True)