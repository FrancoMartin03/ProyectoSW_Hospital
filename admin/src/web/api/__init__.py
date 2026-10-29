from src.core.auth  import get_user_by_email, check_password

def check_user_credentials(email, password):
    """Verifica las credenciales del usuario. Devuelve el usuario si son válidas, o None si no lo son."""
    user = get_user_by_email(email)                             #llama al init de core/auth que valida con la bd los datos del usuario 
    if user is None:
        return None
    if not check_password(password, user.contrasena):  # Verifica la contraseña usando bcrypt
        return None
    return user