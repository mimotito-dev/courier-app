from flask import Blueprint, render_template, request, flash
from .db import get_db
from .utils import ahora

bp = Blueprint("almacen", __name__)
ESTADOS_PAQUETE = ["Conforme", "Con daños", "Faltante"]

@bp.route("/almacen", methods=["GET", "POST"])
def almacen():
    db = get_db()
    if request.method == "POST":
        codigo = request.form.get("codigo", "").strip().upper()
        obs = request.form.get("observaciones", "").strip()
        estado_p = request.form.get("estado_paquete", "")
        resp = request.form.get("responsable", "").strip()
        pedido = db.execute("SELECT id FROM pedidos WHERE codigo = ?", (codigo,)).fetchone()
        if not pedido or estado_p not in ESTADOS_PAQUETE or not resp:
            flash("Debe indicar un pedido existente, el estado del paquete y el responsable.", "error")
        else:
            ts = ahora()
            db.execute(
                """INSERT INTO ingresos_almacen (pedido_id, observaciones, estado_paquete, responsable, fecha)
                   VALUES (?,?,?,?,?)""", (pedido["id"], obs, estado_p, resp, ts))
            db.execute("UPDATE pedidos SET estado = ?, actualizado = ? WHERE id = ?",
                       ("En almacén", ts, pedido["id"]))
            db.commit()
            flash("Ingreso registrado. El pedido pasó a «En almacén».", "ok")
    filas = db.execute(
        """SELECT i.*, p.codigo FROM ingresos_almacen i
           JOIN pedidos p ON p.id = i.pedido_id ORDER BY i.id DESC""").fetchall()
    return render_template("almacen.html", ingresos=filas, estados=ESTADOS_PAQUETE)
