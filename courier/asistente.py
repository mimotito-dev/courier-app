"""CourierBot – asistente local con estructura compatible con IBM Watson Assistant."""
import re
from flask import Blueprint, render_template, request, jsonify
from .db import get_db
from .cotizacion import calcular_tarifa
from .utils import SEDES

bp = Blueprint("asistente", __name__)

HORARIO = "Atendemos de lunes a sábado, de 8:00 a. m. a 7:00 p. m."
SEDES_TXT = "Sedes disponibles: " + ", ".join(SEDES) + "."

def detectar_intencion(texto):
    t = (texto or "").strip().lower()
    if not t:
        return "vacio", {}
    if re.search(r"\b(hola|buenas|buenos días|buenas tardes|hey)\b", t):
        return "saludo", {}
    if re.search(r"\b(gracias|chao|adiós|hasta luego|bye)\b", t):
        return "despedida", {}
    if re.search(r"\b(horario|hora|abren|atienden|atiende)\b", t):
        return "horario_atencion", {}
    if re.search(r"\b(sede|sedes|agencia|agencias|sucursal)\b", t):
        return "consultar_sedes", {}
    # cotizar: busca ciudades y/o peso
    if re.search(r"cotiz|cuesta|precio|cu[aá]nto|costo|tarifa", t):
        origen = destino = None
        for s in SEDES:
            if s.lower() in t:
                if origen is None:
                    origen = s
                elif destino is None and s != origen:
                    destino = s
        m = re.search(r"(\d+(?:[.,]\d+)?)\s*kg", t)
        peso = float(m.group(1).replace(",", ".")) if m else None
        return "cotizar_envio", {"origen": origen, "destino": destino, "peso": peso}
    # estado: busca código CR-...
    m = re.search(r"\b(CR-[A-Z0-9]{6,12})\b", t.upper())
    if m or re.search(r"\b(estado|dónde está|donde esta|seguimiento|pedido|envío|envio)\b", t):
        codigo = m.group(1) if m else None
        return "consultar_estado", {"codigo": codigo}
    return "sin_intencion", {}


def responder(intencion, entidades):
    if intencion == "vacio":
        return "Escribe un mensaje. Puedo ayudarte con el estado de un pedido, una cotización, horarios o sedes."
    if intencion == "saludo":
        return ("Hola, soy CourierBot, el asistente de CourierApp. "
                "Puedo: 1) consultar el estado de tu pedido con el código CR-…, "
                "2) cotizar un envío, 3) indicarte horarios y 4) listar las sedes.")
    if intencion == "despedida":
        return "¡Gracias por usar CourierApp! Que tengas un buen día."
    if intencion == "horario_atencion":
        return HORARIO
    if intencion == "consultar_sedes":
        return SEDES_TXT
    if intencion == "consultar_estado":
        codigo = entidades.get("codigo")
        if not codigo:
            return "Indícame el código de seguimiento (formato CR-XXXXXXXX) para consultar el estado."
        row = get_db().execute(
            "SELECT codigo, estado, sede_actual, actualizado FROM pedidos WHERE codigo = ?",
            (codigo,)).fetchone()
        if not row:
            return f"No encontré un pedido con el código {codigo}."
        return (f"Pedido {row['codigo']}: estado «{row['estado']}», "
                f"sede actual {row['sede_actual'] or '—'}, "
                f"última actualización {row['actualizado'] or '—'}.")
    if intencion == "cotizar_envio":
        o, d, p = entidades.get("origen"), entidades.get("destino"), entidades.get("peso")
        faltan = []
        if not o:
            faltan.append("origen")
        if not d:
            faltan.append("destino")
        if not p:
            faltan.append("peso en kg")
        if faltan:
            return "Para cotizar necesito: " + ", ".join(faltan) + ". Ejemplo: «Cotizar de Lima a Cusco 3 kg»."
        monto = calcular_tarifa(o, d, p)
        return f"Cotización {o} → {d}, {p} kg: S/ {monto:.2f}."
    return ("No entendí tu mensaje. Puedo ayudarte con: estado de pedido (código CR-…), "
            "cotización (origen, destino y peso), horarios o sedes.")


@bp.route("/asistente", methods=["GET", "POST"])
def chat():
    historial = []
    if request.method == "POST":
        # soporte JSON (API) y formulario
        if request.is_json:
            data = request.get_json(silent=True) or {}
            mensaje = (data.get("mensaje") or "").strip()
            intencion, entidades = detectar_intencion(mensaje)
            texto = responder(intencion, entidades)
            return jsonify({"intencion": intencion, "respuesta": texto})
        mensaje = (request.form.get("mensaje") or "").strip()
        intencion, entidades = detectar_intencion(mensaje)
        texto = responder(intencion, entidades)
        historial = [
            {"rol": "usuario", "texto": mensaje},
            {"rol": "bot", "texto": texto},
        ]
    return render_template("asistente.html", historial=historial)
