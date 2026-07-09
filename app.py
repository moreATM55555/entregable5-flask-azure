import os
import time

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

app = Flask(__name__)

# --- Configuración de la base de datos desde variables de entorno ---
# Nunca ponemos credenciales fijas en el código: se leen del entorno (.env / Azure).
db_user = os.getenv("DB_USER", "appuser")
db_password = os.getenv("DB_PASSWORD", "apppassword")
db_host = os.getenv("DB_HOST", "localhost")
db_port = os.getenv("DB_PORT", "3306")
db_name = os.getenv("DB_NAME", "appdb")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# --- Modelo ---
class Item(db.Model):
    __tablename__ = "items"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    descripcion = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
        }


# --- Endpoints ---
@app.route("/")
def index():
    return jsonify({"mensaje": "API Entregable 5 en funcionamiento"}), 200


@app.route("/health")
def health():
    # Comprueba que la conexión con la base de datos funciona (para la fase de validación).
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as error:
        return jsonify({"status": "error", "database": str(error)}), 500


@app.route("/items", methods=["GET"])
def listar_items():
    items = Item.query.all()
    return jsonify([item.to_dict() for item in items]), 200


@app.route("/items", methods=["POST"])
def crear_item():
    datos = request.get_json(silent=True)

    if not datos or "nombre" not in datos:
        return jsonify({"error": "El campo 'nombre' es obligatorio"}), 400

    nuevo = Item(
        nombre=datos["nombre"],
        descripcion=datos.get("descripcion"),
    )
    db.session.add(nuevo)
    db.session.commit()

    return jsonify(nuevo.to_dict()), 201


# --- Inicialización de la base de datos con reintentos ---
# MySQL tarda unos segundos en estar listo cuando se levanta con docker-compose,
# así que reintentamos varias veces antes de rendirnos.
def init_db(max_retries=10, delay=3):
    for intento in range(1, max_retries + 1):
        try:
            with app.app_context():
                db.create_all()
            print("Base de datos inicializada correctamente")
            return
        except Exception as error:
            print(f"Intento {intento}/{max_retries} - la BD no está lista todavía: {error}")
            time.sleep(delay)
    print("No se pudo conectar con la base de datos tras varios intentos")


init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
