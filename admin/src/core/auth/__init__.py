import bcrypt
from src.core.modelos.users.user import Usuario  
from src.core.auth.revoked_token import RevokedToken
from src.core.database import db

def get_user_by_email(email):
    """Obtiene un usuario por su correo electrónico. Devuelve None si no se encuentra."""
    if not email:
        return None
    return db.session.query(Usuario).filter_by(email=email).first()

def get_user_by_id(user_id):
    """Obtiene un usuario por su ID primario. Devuelve None si no se encuentra."""
    if not user_id:
        return None
    return db.session.get(Usuario, user_id)

def check_password(password, password_hash):
    """Verifica si la contraseña proporcionada coincide con el hash almacenado."""
    if not password or not password_hash:
        return False
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

def revoke_token(jti: str, expires_at):
    """Revoca un token agregándolo a la tabla de tokens revocados.
    Devuelve False si no se pudo (por ejemplo, porque ya estaba revocado)."""
    try:
        revoked_token = RevokedToken(jti=jti, expires_at=expires_at)
        db.session.add(revoked_token)
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False

def is_token_revoked(payload):
    """Verifica si un token ha sido revocado recibiendo el payload del JWT."""
    jti = payload.get("jti") if isinstance(payload, dict) else payload
    if not jti:
        return True
    revoked_token = db.session.get(RevokedToken, jti)
    return revoked_token is not None

def has_permission(user, permission_name):
    """Verifica si el usuario cuenta con un permiso específico."""
    if not user or not user.rol or not user.rol.permisos:
        return False
    
    # Compara contra el atributo nombrePermiso de la tabla permiso
    return any(
        getattr(p, 'nombrePermiso', getattr(p, 'nombre', None)) == permission_name 
        for p in user.rol.permisos
    )