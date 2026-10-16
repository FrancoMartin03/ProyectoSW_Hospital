from flask import Flask, redirect, url_for, session, render_template
from flask_session import Session
from src.core.database import db, init_app as init_db
from src.web.config import config  
import os
import shutil


# Inicializar la extensión de FlaskSession
server_session = Session()

def create_app(env_name='production', env=None, **kwargs):
    if env is not None:
        env_name = env

    app = Flask(__name__, static_folder=os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "static")
    ),)
    
    # Cargar la configuración según el entorno
    app.config.from_object(config[env_name])

    #asi cada vez que se levante o baje el sistema, se cierre la sesion
    # Limpiar los archivos de sesión al arrancar sin romper el enlace simbólico de Capistrano
    SESSION_DIR = os.path.join(os.getcwd(), 'flask_session')
    if os.path.exists(SESSION_DIR) and not os.path.islink(SESSION_DIR):
        shutil.rmtree(SESSION_DIR)
    elif os.path.exists(SESSION_DIR) and os.path.islink(SESSION_DIR):
        # Si es un symlink, borramos el contenido interno pero mantenemos el enlace
        for file in os.listdir(SESSION_DIR):
            file_path = os.path.join(SESSION_DIR, file)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f"No se pudo limpiar el archivo de sesión {file_path}: {e}")
    
    # Inicializar FlaskSession y la base de datos
    server_session.init_app(app)
    init_db(app)

    from src.web.handlers.error import error_401, error_403, error_404, error_500
    app.register_error_handler(401, error_401)
    app.register_error_handler(403, error_403)
    app.register_error_handler(404, error_404)
    app.register_error_handler(500, error_500)
    
    with app.app_context():
        from src.core.modelos.users.user import Usuario
        from src.core.modelos.users.rol import Rol
        from src.core.modelos.users.permiso import Permiso
        from src.core.modelos.sectores.sector import Sector
        from src.core.modelos.pedidos.pedido import Pedido  
        from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
        from src.core.modelos.solicitudes.menu import Menu
        from src.core.modelos.solicitudes.tipoMenu import TipoMenu
        from src.core.modelos.entregas.entrega import Entrega
        from src.core.modelos.autorizaciones.autorizacion import Autorizacion
        from src.core.modelos.cuotas.cuota import Cuota
        from src.core.modelos.personas.persona import Persona
        from src.core.modelos.personas.tipoPersona import TipoPersona
        
    @app.route('/')
    def home():
        if 'user_id' not in session:                            #si no esta logueado, redirige al formulario de login
            return redirect(url_for('auth.login_form'))
        return render_template('home.html')

    # importacion y registro de todos los blueprints
    from src.web.controllers.authController import auth_bp
    #blueprint de logueo
    app.register_blueprint(auth_bp)
    from src.web.controllers.userController import users_bp
    #blueprint de usuarios
    app.register_blueprint(users_bp)
    from src.web.controllers.personnelController import personnel_bp
        #blueprint de usuarios
    app.register_blueprint(personnel_bp)
    from src.web.controllers.authorizationController import authorizations_bp
    # blueprint de autorizaciones
    app.register_blueprint(authorizations_bp)
    from src.web.controllers.deliveryController import delivery_bp
    # blueprint de entregas y comidas
    app.register_blueprint(delivery_bp)
    from src.web.controllers.authorizedMealsController import meals_bp
    app.register_blueprint(meals_bp)
    from src.web.controllers.requestController import requests_bp, requests_view_bp
    # blueprint de pedidos (API y pantalla)
    app.register_blueprint(requests_bp)
    app.register_blueprint(requests_view_bp)
    from src.web.controllers.quotaController import quotas_bp, quotas_view_bp
    # blueprint de cupos (API y pantalla)
    app.register_blueprint(quotas_bp)
    app.register_blueprint(quotas_view_bp)

    from src.web.controllers.summaryController import summary_bp         #blueprint de resumenes
    app.register_blueprint(summary_bp)
    from src.web.controllers.sectorController import sector_bp           #blueprint de sectores
    app.register_blueprint(sector_bp)
    from src.web.controllers.generalSettingsController import generalSettings_bp
    app.register_blueprint(generalSettings_bp)

    # Deshabilitar almacenamiento en caché para respuestas HTML dinámicas (para que no vuelva a aparecer el flash si volves para atras con flecha de navegador)
    @app.after_request
    def no_cache_html(response):
        if "text/html" in response.headers.get("Content-Type", ""):
            response.headers["Cache-Control"] = (
                "no-store, no-cache, must-revalidate, max-age=0"
            )
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    
    return app
