from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "chave_secreta_legion"

# ---------- BANCO DE DADOS ----------
def criar_banco():
    conn = sqlite3.connect("legion.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

criar_banco()

# Conectar ao banco
def conectar():
    return sqlite3.connect("legion.db")

# ---------- ROTAS ----------

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/produtos")
def produtos():
    lista_produtos = [
    {
        "nome": "Whey Protein Isolado (1kg)",
        "preco": "R$ 159,90",
        "img": "https://i.imgur.com/6f0x1pS.png"
    },
    {
        "nome": "Creatina Monohidratada (300g)",
        "preco": "R$ 89,90",
        "img": "https://i.imgur.com/TPwA6ol.png"
    },
    {
        "nome": "Pré-Treino Explosive Pump",
        "preco": "R$ 119,90",
        "img": "https://i.imgur.com/FYg1gRQ.png"
    },
    {
        "nome": "BCAA 4:1:1 (120 cápsulas)",
        "preco": "R$ 69,90",
        "img": "https://i.imgur.com/eAqc5jr.png"
    },
    {
        "nome": "Glutamina (300g)",
        "preco": "R$ 74,90",
        "img": "https://i.imgur.com/dUZ6Xx1.png"
    },
    {
        "nome": "Multivitamínico UltraForce",
        "preco": "R$ 49,90",
        "img": "https://i.imgur.com/PmHlxNs.png"
    },
]


    return render_template("produtos.html", produtos=lista_produtos)


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")

@app.route("/contato")
def contato():
    return render_template("contato.html")

# Cadastro
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form["nome"]
        email = request.form["email"]
        senha = generate_password_hash(request.form["senha"])

        conn = conectar()
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)",
                           (nome, email, senha))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except:
            conn.close()
            return render_template("cadastro.html", erro="Email já cadastrado!")

    return render_template("cadastro.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        senha = request.form["senha"]

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE email=?", (email,))
        usuario = cursor.fetchone()
        conn.close()

        if usuario and check_password_hash(usuario[3], senha):
            session["usuario"] = usuario[1]  # nome
            return redirect(url_for("painel"))
        else:
            return render_template("login.html", erro="Login inválido!")

    return render_template("login.html")

# Painel protegido
@app.route("/painel")
def painel():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return render_template("painel.html", usuario=session["usuario"])

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
