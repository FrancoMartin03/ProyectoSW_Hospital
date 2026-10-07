from flask import Flask
from flask import render_template, redirect, url_for
from .config import config
from .handlers import error
from src.core import database
from .controllers.authorizationController import authorizations_bp
from .controllers.quotaController import quotas_bp

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])
    print(f"Configuración cargada: {env}")

    database.init_app(app)
    database.load_models()
    @app.route('/')
    def home():
        return redirect(url_for('authorizations.list_authorizations'))




    app.register_error_handler(404, error.error_404)
    app.register_error_handler(401, error.error_401)
    app.register_error_handler(500, error.error_500)
    
    @app.cli.command('reset-db')
    def reset_db():
        database.reset_db()
        print("Se reinicio la base de datos")

    app.register_blueprint(authorizations_bp)
    app.register_blueprint(quotas_bp)

    return app
