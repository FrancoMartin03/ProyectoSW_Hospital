import uuid 
from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app

def create_access_token(user):
    """Crea un token de acceso JWT para el usuario y su fecha de vencimiento."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=current_app.config.get("ACCESS_TOKEN_EXPIRES_MINUTES", 720)) 
    payload = {
        # sub es el "subject": a quien identifica el token. En este caso, el id del usuario.
        "sub": str(user.user_id),
        # exp es el "expiration": momento en que expira el token. Se calcula sumando los minutos de expiración a la fecha actual.
        "exp": expires_at,
        "iat": now,  # issued at: momento en que se emitió el token
        "jti": str(uuid.uuid4())  # Identificador único del token
    }
    token = jwt.encode(payload, current_app.config["ACCESS_TOKEN_SECRET"], algorithm="HS256")
    return token, expires_at

def decode_access_token(token):
    """Verifica firma y vencimiento y devuelve el payload
    Lanza jwt.ExpiredSignatureError si expiró, jwt.InvalidTokenError si es inválido."""
    return jwt.decode(token, 
                      current_app.config["ACCESS_TOKEN_SECRET"], 
                      algorithms=["HS256"], 
                      options={"require": ["sub", "jti", "iat", "exp"]}) # con las claves que se mandaron cuando se creo el token