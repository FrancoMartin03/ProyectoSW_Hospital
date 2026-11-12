from flask import Blueprint, jsonify, render_template, request, redirect, url_for, flash, session
from src.core.services.authService import AuthService
from src.core.excepciones.excepciones import AppError

# Blueprint para autenticación 
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/me', methods=['GET'])
def get_authenticated_user():
    """Devuelve los datos del usuario autenticado mediante un token Bearer."""
    authorization = request.headers.get("Authorization", "").strip().split()
    if len(authorization) != 2 or authorization[0].lower() != "bearer":
        return jsonify({
            "error": "Se requiere un token de acceso Bearer válido.",
            "status": 401,
        }), 401

    try:
        user = AuthService.get_user_from_access_token(authorization[1])
    except ValueError:
        return jsonify({
            "error": "El token de acceso es inválido o expiró.",
            "status": 401,
        }), 401

    name_parts = user.nombreCompleto.split(maxsplit=1)
    nombre = name_parts[0] if name_parts else ""
    apellido = name_parts[1] if len(name_parts) > 1 else ""

    return jsonify({
        "id": user.user_id,
        "nombre": nombre,
        "apellido": apellido,
        "email": user.email,
        "rol": user.rol.nombre if user.rol else None,
        "sector": (
            {"id": user.sector.sector_id, "nombre": user.sector.nombre}
            if user.sector
            else None
        ),
    }), 200

@auth_bp.route('/login', methods=['GET'])
def login_form():
    """Muestra el formulario de inicio de sesión."""
    # Si ya esta logueado, se redirige al inicio
    if 'user_id' in session:
        return redirect(url_for('home')) 
    return render_template('auth/login.html')

@auth_bp.route('/login', methods=['POST'])
def login():
    """Procesa las credenciales enviadas desde el formulario HTML."""
    email = request.form.get('email', '').strip()                      
    password = request.form.get('contrasena') or request.form.get('password')    # se pone password para evitar posible fallo

    if not email or not password:
        error_payload = {"error": "Se debe ingresar correo electrónico y contraseña.", "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash("Se debe ingresar correo electrónico y contraseña.", "danger")
        return redirect(url_for('auth.login_form'))

    try:
        # Se llama al servicio para autenticar
        user = AuthService.authenticate(email, password)

        # se limpian los errores anteriores
        session.pop('_flashes', None)                           # es decir, por fallos de credenciales por ejemplo
        
        # Carga los datos en FlaskSession
        session_data = AuthService.get_session_data(user)
        for key, value in session_data.items():
            session[key] = value
        session.modified = True
        
        # Muestra los datos de éxito en formato JSON en la consola
        success_payload = {
            "message": "Autenticación exitosa",
            "status": 200,
            "session": dict(session)
        }
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        return redirect(url_for('home')) 

    except AppError as e:                                 # Atrapa AppError y muestra el flash en la app privada 
        error_payload = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} Error: {error_payload}")

        flash(e.mensaje, "danger")
        return redirect(url_for('auth.login_form'))

@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():
    """Cierra la sesión y redirige al login."""
    session.clear()                                             # se limpia la session
    
    success_payload = {"message": "Sesión cerrada correctamente.", "status": 200}
    print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for('auth.login_form'))