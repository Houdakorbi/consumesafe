"""Entry point: flask --app app.wsgi run"""
from . import create_app

app = create_app()
app.config["SECRET_KEY"] = "consumesafe-secret-2026"  # TODO: move it later

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
