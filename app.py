import os
from datetime import timedelta
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# ===== DB (RDS MySQL) =====
DB_DIALECT = os.getenv("DB_DIALECT", "mysql+pymysql")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "password")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "mydb")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"{DB_DIALECT}://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ===== JWT (бонус) =====
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "change-me")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)
jwt = JWTManager(app)

# ===== Swagger =====
app.config["SWAGGER"] = {"title": "My API", "uiversion": 3}
swagger = Swagger(app)

# ===== Модель =====
class Note(db.Model):
    __tablename__ = "notes"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    body = db.Column(db.Text, nullable=False)

# ===== Ендпоїнти =====
@app.get("/health")
def health():
    """Health check
    ---
    responses:
      200:
        description: OK
    """
    return jsonify(status="ok"), 200

@app.post("/auth/login")
def login():
    """Get JWT token
    ---
    requestBody:
      required: true
      content:
        application/json:
          schema:
            properties:
              username: {type: string}
              password: {type: string}
    responses:
      200:
        description: token issued
    """
    data = request.get_json(force=True)
    if data.get("username") == "admin" and data.get("password") == "admin":
        return jsonify(access_token=create_access_token(identity="admin"))
    return jsonify(msg="bad credentials"), 401

@app.get("/notes")
def list_notes():
    """List notes
    ---
    responses:
      200:
        description: list of notes
    """
    items = Note.query.all()
    return jsonify([{"id": n.id, "title": n.title, "body": n.body} for n in items])

@app.post("/notes")
@jwt_required()
def create_note():
    """Create note (JWT required)
    ---
    security:
      - bearerAuth: []
    requestBody:
      required: true
      content:
        application/json:
          schema:
            properties:
              title: {type: string}
              body: {type: string}
    responses:
      201:
        description: created
    """
    _user = get_jwt_identity()
    data = request.get_json(force=True)
    n = Note(title=data["title"], body=data["body"])
    db.session.add(n)
    db.session.commit()
    return jsonify(id=n.id), 201

# OpenAPI security scheme для JWT
swagger.template = {
  "components": {
    "securitySchemes": {
      "bearerAuth": { "type": "http", "scheme": "bearer", "bearerFormat": "JWT" }
    }
  }
}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
