# Lab: Flask + RDS MySQL on AWS
- Swagger UI: /apidocs
- Health: /health
- JWT login: POST /auth/login { "username":"admin","password":"admin" }
- Protected: POST /notes (Bearer JWT)

## Env
cp .env.example .env  # set RDS creds

## Run locally
pip install -r requirements.txt
python app.py
