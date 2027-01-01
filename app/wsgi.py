"""Entry point: flask --app app.wsgi run"""
from . import create_app

app = create_app()
