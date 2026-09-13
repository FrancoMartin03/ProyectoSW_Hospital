from flask import Flask

def create_app():
    app = Flask(__name__)

    @app.route('/')
    def home():
        nuestroGrupo = 'Grupo 19'
        return f"Hola mundo, {nuestroGrupo}"

    return app