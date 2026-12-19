from flask import Blueprint, render_template, request, flash
from .db import get_db
from .utils import SEDES, ahora

bp = Blueprint("cotizacion", __name__)
TARIFA_BASE = 8.0
POR_KG = 2.5
FACTOR_MISMA_SEDE = 1.0
FACTOR_OTRA_SEDE = 1.5

def calcular_tarifa(origen, destino, peso_kg):
    factor = FACTOR_MISMA_SEDE if origen == destino else FACTOR_OTRA_SEDE
    return round((TARIFA_BASE + POR_KG * peso_kg) * factor, 2)

@bp.route("/cotizar", methods=["GET", "POST"])
def cotizar():
    monto = None
    if request.method == "POST":
        origen = request.form.get("origen", "")
        destino = request.form.get("destino", "")
        try:
            peso = float(request.form.get("peso", ""))
        except ValueError:
            peso = 0
        if origen not in SEDES or destino not in SEDES or peso <= 0:
            flash("Origen, destino y un peso mayor a cero son obligatorios.", "error")
        else:
            monto = calcular_tarifa(origen, destino, peso)
            db = get_db()
            db.execute(
                "INSERT INTO cotizaciones (origen, destino, peso_kg, monto, fecha) VALUES (?,?,?,?,?)",
                (origen, destino, peso, monto, ahora()))
            db.commit()
    return render_template("cotizar.html", sedes=SEDES, monto=monto)
