"""
vulnerabilidades-service — EthiAudit
Registro y clasificación de vulnerabilidades.
Llama a auditorias-service para validar que la auditoría existe.
"""
import os
import requests
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "ethiaudit")
DB_USER = os.environ.get("DB_USER", "svc_vulnerabilidades")
DB_PASS = os.environ.get("DB_PASS", "changeme")

AUDITORIAS_URL = os.environ.get("AUDITORIAS_SERVICE_URL", "http://auditorias-service:8081")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    f"?options=-csearch_path%3Dvulnerabilidades"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Vulnerabilidad(db.Model):
    __tablename__ = "vulnerabilidades"
    __table_args__ = {"schema": "vulnerabilidades"}

    id = db.Column(db.Integer, primary_key=True)
    auditoria_id = db.Column(db.Integer, nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    severidad = db.Column(db.String(20), default="media")  # critica/alta/media/baja
    descripcion = db.Column(db.Text)
    cve = db.Column(db.String(50))
    estado = db.Column(db.String(50), default="abierta")

    def to_dict(self):
        return {
            "id": self.id,
            "auditoria_id": self.auditoria_id,
            "titulo": self.titulo,
            "severidad": self.severidad,
            "descripcion": self.descripcion,
            "cve": self.cve,
            "estado": self.estado,
        }


with app.app_context():
    db.create_all()


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "vulnerabilidades-service"}), 200


@app.get("/api/vulnerabilidades")
def list_vulnerabilidades():
    items = Vulnerabilidad.query.all()
    return jsonify([v.to_dict() for v in items]), 200


@app.post("/api/vulnerabilidades")
def create_vulnerabilidad():
    data = request.get_json()
    if not data or not data.get("titulo") or not data.get("auditoria_id"):
        return jsonify({"error": "titulo y auditoria_id son requeridos"}), 400

    # Comunicación inter-servicio: valida que la auditoría existe
    try:
        resp = requests.get(
            f"{AUDITORIAS_URL}/api/auditorias/{data['auditoria_id']}", timeout=5
        )
        if resp.status_code == 404:
            return jsonify({"error": "Auditoría no encontrada"}), 404
    except requests.RequestException as e:
        return jsonify({"error": f"Error al contactar auditorias-service: {str(e)}"}), 503

    v = Vulnerabilidad(
        auditoria_id=data["auditoria_id"],
        titulo=data["titulo"],
        severidad=data.get("severidad", "media"),
        descripcion=data.get("descripcion", ""),
        cve=data.get("cve", ""),
        estado=data.get("estado", "abierta"),
    )
    db.session.add(v)
    db.session.commit()
    return jsonify(v.to_dict()), 201


@app.get("/api/vulnerabilidades/<int:id>")
def get_vulnerabilidad(id):
    v = db.session.get(Vulnerabilidad, id)
    if not v:
        return jsonify({"error": "No encontrada"}), 404
    return jsonify(v.to_dict()), 200


@app.get("/api/vulnerabilidades/auditoria/<int:auditoria_id>")
def get_by_auditoria(auditoria_id):
    items = Vulnerabilidad.query.filter_by(auditoria_id=auditoria_id).all()
    return jsonify([v.to_dict() for v in items]), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8082)
