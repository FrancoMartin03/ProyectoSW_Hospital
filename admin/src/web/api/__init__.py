

def check_user_credentials(email, password):
    """Verifica las credenciales del usuario. Devuelve el usuario si son válidas, o None si no lo son."""
    user = get_user_by_email(email)
    if user is None:
        return None
    if not check_password(password, user.password_hash):
        return None
    return user