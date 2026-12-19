from flask import Blueprint, render_template, request, flash
from .db import get_db

bp = Blueprint("clientes", __name__)
TIPOS_DOC = ["DNI", "RUC", "CE"]

@bp.route("/clientes", methods=["GET", "POST"])
def clientes():
    db = get_db()
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        tipo = request.form.get("tipo_doc", "").strip()
        nro = request.form.get("nro_doc", "").strip()
        tel = request.form.get("telefono", "").strip()
        correo = request.form.get("correo", "").strip()
        if not nombre or tipo not in TIPOS_DOC or not nro:
            flash("Nombre, tipo y número de documento son obligatorios.", "error")
        elif db.execute("SELECT 1 FROM clientes WHERE nro_doc = ?", (nro,)).fetchone():
            flash("Ya existe un cliente con ese documento.", "error")
        else:
            db.execute(
                "INSERT INTO clientes (nombre, tipo_doc, nro_doc, telefono, correo) VALUES (?,?,?,?,?)",
                (nombre, tipo, nro, tel, correo))
            db.commit()
            flash("Cliente registrado.", "ok")
    q = request.args.get("q", "").strip()
    if q:
        like = f"%{q}%"
        filas = db.execute(
            "SELECT * FROM clientes WHERE nombre LIKE ? OR nro_doc LIKE ? ORDER BY id DESC",
            (like, like)).fetchall()
    else:
        filas = db.execute("SELECT * FROM clientes ORDER BY id DESC").fetchall()
    return render_template("clientes.html", clientes=filas, tipos=TIPOS_DOC, q=q)
