"""
auditorias-service — EthiAudit
Gestión de objetivos y auditorías de seguridad.
"""
import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import date

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "ethiaudit")
DB_USER = os.environ.get("DB_USER", "svc_auditorias")
DB_PASS = os.environ.get("DB_PASS", "changeme")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    f"?options=-csearch_path%3Dauditorias"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Auditoria(db.Model):
    __tablename__ = "auditorias"
    __table_args__ = {"schema": "auditorias"}

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    alcance = db.Column(db.Text)
    estado = db.Column(db.String(50), default="pendiente")
    fecha_inicio = db.Column(db.Date, default=date.today)
    fecha_fin = db.Column(db.Date)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "alcance": self.alcance,
            "estado": self.estado,
            "fecha_inicio": str(self.fecha_inicio) if self.fecha_inicio else None,
            "fecha_fin": str(self.fecha_fin) if self.fecha_fin else None,
        }


with app.app_context():
    db.create_all()


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "auditorias-service"}), 200


@app.get("/api/auditorias")
def list_auditorias():
    items = Auditoria.query.all()
    return jsonify([a.to_dict() for a in items]), 200


@app.post("/api/auditorias")
def create_auditoria():
    data = request.get_json()
    if not data or not data.get("nombre"):
        return jsonify({"error": "nombre es requerido"}), 400
    a = Auditoria(
        nombre=data["nombre"],
        alcance=data.get("alcance", ""),
        estado=data.get("estado", "pendiente"),
    )
    db.session.add(a)
    db.session.commit()
    return jsonify(a.to_dict()), 201


@app.get("/api/auditorias/<int:id>")
def get_auditoria(id):
    a = db.session.get(Auditoria, id)
    if not a:
        return jsonify({"error": "No encontrada"}), 404
    return jsonify(a.to_dict()), 200


@app.put("/api/auditorias/<int:id>")
def update_auditoria(id):
    a = db.session.get(Auditoria, id)
    if not a:
        return jsonify({"error": "No encontrada"}), 404
    data = request.get_json()
    if "nombre" in data:
        a.nombre = data["nombre"]
    if "alcance" in data:
        a.alcance = data["alcance"]
    if "estado" in data:
        a.estado = data["estado"]
    if "fecha_fin" in data:
        a.fecha_fin = data["fecha_fin"]
    db.session.commit()
    return jsonify(a.to_dict()), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8081)
