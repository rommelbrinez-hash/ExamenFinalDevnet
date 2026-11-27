import sqlite3
from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
DB = "usuarios.db"


def conectar():
    return sqlite3.connect(DB)


def iniciar_db():
    con = conectar()
    con.execute(
        "CREATE TABLE IF NOT EXISTS usuarios ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "usuario TEXT UNIQUE NOT NULL, "
        "hash TEXT NOT NULL)"
    )
    con.commit()
    con.close()


@app.route("/")
def inicio():
    return "Sitio de usuarios - Examen Final DevNet (puerto 5800)\n"


@app.route("/signup", methods=["POST"])
def signup():
    datos = request.get_json(silent=True) or {}
    usuario = datos.get("usuario", "").strip()
    password = datos.get("password", "")
    if not usuario or not password:
        return jsonify({"error": "Debe enviar usuario y password"}), 400
    try:
        con = conectar()
        con.execute(
            "INSERT INTO usuarios (usuario, hash) VALUES (?, ?)",
            (usuario, generate_password_hash(password)),
        )
        con.commit()
        con.close()
    except sqlite3.IntegrityError:
        return jsonify({"error": "El usuario ya existe"}), 409
    return jsonify({"mensaje": f"Usuario {usuario} creado correctamente"}), 201


@app.route("/login", methods=["POST"])
def login():
    datos = request.get_json(silent=True) or {}
    usuario = datos.get("usuario", "").strip()
    password = datos.get("password", "")
    con = conectar()
    fila = con.execute(
        "SELECT hash FROM usuarios WHERE usuario = ?", (usuario,)
    ).fetchone()
    con.close()
    if fila and check_password_hash(fila[0], password):
        return jsonify({"mensaje": f"Usuario {usuario} validado correctamente"}), 200
    return jsonify({"error": "Usuario o contraseña incorrectos"}), 401


if __name__ == "__main__":
    iniciar_db()
    app.run(host="0.0.0.0", port=5800)

