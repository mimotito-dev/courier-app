from flask import Blueprint, render_template, request
from .db import get_db

bp = Blueprint("seguimiento", __name__)

@bp.route("/seguimiento")
def seguimiento():
    codigo = request.args.get("codigo", "").strip().upper()
    pedido = None
    if codigo:
        pedido = get_db().execute(
            "SELECT codigo, estado, sede_actual, actualizado FROM pedidos WHERE codigo = ?",
            (codigo,)).fetchone()
    return render_template("seguimiento.html", codigo=codigo, pedido=pedido)
