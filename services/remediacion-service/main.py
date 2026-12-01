"""
remediacion-service — EthiAudit
Seguimiento de remediación y notificaciones vía SNS.
Llama a vulnerabilidades-service para obtener datos de la vulnerabilidad.
"""
import os
import boto3
import requests
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "ethiaudit")
DB_USER = os.environ.get("DB_USER", "svc_remediacion")
DB_PASS = os.environ.get("DB_PASS", "changeme")

VULNERABILIDADES_URL = os.environ.get(
    "VULNERABILIDADES_SERVICE_URL", "http://vulnerabilidades-service:8082"
)
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    f"?options=-csearch_path%3Dremediaciones"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Remediacion(db.Model):
    __tablename__ = "remediaciones"
    __table_args__ = {"schema": "remediaciones"}

    id = db.Column(db.Integer, primary_key=True)
    vulnerabilidad_id = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(50), default="pendiente")  # pendiente/en_proceso/corregida
    comentario = db.Column(db.Text)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "vulnerabilidad_id": self.vulnerabilidad_id,
            "estado": self.estado,
            "comentario": self.comentario,
            "fecha_actualizacion": str(self.fecha_actualizacion),
        }


with app.app_context():
    db.create_all()


def publish_sns(mensaje: str):
    """Publica una notificación en SNS si el ARN está configurado."""
    if not SNS_TOPIC_ARN:
        return
    try:
        sns = boto3.client("sns", region_name=AWS_REGION)
        sns.publish(TopicArn=SNS_TOPIC_ARN, Message=mensaje, Subject="EthiAudit – Remediación actualizada")
    except Exception as e:
        app.logger.warning(f"SNS publish falló: {e}")


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "remediacion-service"}), 200


@app.get("/api/remediaciones")
def list_remediaciones():
    items = Remediacion.query.all()
    return jsonify([r.to_dict() for r in items]), 200


@app.post("/api/remediaciones")
def create_remediacion():
    data = request.get_json()
    if not data or not data.get("vulnerabilidad_id"):
        return jsonify({"error": "vulnerabilidad_id es requerido"}), 400

    # Comunicación inter-servicio: valida que la vulnerabilidad existe
    try:
        resp = requests.get(
            f"{VULNERABILIDADES_URL}/api/vulnerabilidades/{data['vulnerabilidad_id']}", timeout=5
        )
        if resp.status_code == 404:
            return jsonify({"error": "Vulnerabilidad no encontrada"}), 404
        vuln = resp.json()
    except requests.RequestException as e:
        return jsonify({"error": f"Error al contactar vulnerabilidades-service: {str(e)}"}), 503

    r = Remediacion(
        vulnerabilidad_id=data["vulnerabilidad_id"],
        estado=data.get("estado", "pendiente"),
        comentario=data.get("comentario", ""),
    )
    db.session.add(r)
    db.session.commit()

    publish_sns(
        f"Nueva remediación creada para vulnerabilidad '{vuln.get('titulo', '')}' "
        f"(id={data['vulnerabilidad_id']}). Estado: {r.estado}."
    )
    return jsonify(r.to_dict()), 201


@app.put("/api/remediaciones/<int:id>")
def update_remediacion(id):
    r = db.session.get(Remediacion, id)
    if not r:
        return jsonify({"error": "No encontrada"}), 404
    data = request.get_json()
    if "estado" in data:
        r.estado = data["estado"]
    if "comentario" in data:
        r.comentario = data["comentario"]
    r.fecha_actualizacion = datetime.utcnow()
    db.session.commit()

    publish_sns(
        f"Remediación {id} actualizada. Nuevo estado: {r.estado}. "
        f"Vulnerabilidad id={r.vulnerabilidad_id}."
    )
    return jsonify(r.to_dict()), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8083)
