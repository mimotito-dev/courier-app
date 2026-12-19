from flask import Flask, render_template
from . import db

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(SECRET_KEY="dev", DATABASE="courier.db")
    if test_config:
        app.config.update(test_config)
    app.teardown_appcontext(db.close_db)
    with app.app_context():
        db.init_db()

    from . import clientes, cotizacion, pedidos, seguimiento, almacen, asistente
    for m in (clientes, cotizacion, pedidos, seguimiento, almacen, asistente):
        app.register_blueprint(m.bp)

    @app.route("/")
    def inicio():
        return render_template("inicio.html")

    return app
