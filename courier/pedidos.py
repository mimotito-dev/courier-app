import uuid
from flask import Blueprint, render_template, request, flash
from .db import get_db
from .utils import SEDES, ahora

bp = Blueprint("pedidos", __name__)

def generar_codigo():
    return "CR-" + uuid.uuid4().hex[:8].upper()

@bp.route("/pedidos", methods=["GET", "POST"])
def pedidos():
    db = get_db()
    if request.method == "POST":
        cliente_id = request.form.get("cliente_id", "")
        dest = request.form.get("destinatario", "").strip()
        origen = request.form.get("origen", "")
        destino = request.form.get("destino", "")
        desc = request.form.get("descripcion", "").strip()
        cliente = db.execute("SELECT 1 FROM clientes WHERE id = ?", (cliente_id,)).fetchone()
        if not (cliente and dest and origen in SEDES and destino in SEDES and desc):
            flash("Remitente, destinatario, sedes y descripción son obligatorios.", "error")
        else:
            codigo = generar_codigo()
            db.execute(
                """INSERT INTO pedidos (codigo, cliente_id, destinatario, origen, destino,
                   descripcion, estado, sede_actual, actualizado) VALUES (?,?,?,?,?,?,?,?,?)""",
                (codigo, cliente_id, dest, origen, destino, desc, "Registrado", origen, ahora()))
            db.commit()
            flash(f"Pedido registrado. Código de seguimiento: {codigo}", "ok")
    filas = db.execute(
        """SELECT p.*, c.nombre AS remitente FROM pedidos p
           JOIN clientes c ON c.id = p.cliente_id ORDER BY p.id DESC""").fetchall()
    clientes = db.execute("SELECT id, nombre FROM clientes ORDER BY nombre").fetchall()
    return render_template("pedidos.html", pedidos=filas, clientes=clientes, sedes=SEDES)
