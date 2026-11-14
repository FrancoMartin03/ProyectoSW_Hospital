import uuid 
from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app

# Tipos de token: clave de config con su duración en minutos y valor por defecto
TOKEN_TYPES = {
    "access": ("ACCESS_TOKEN_EXPIRES_MINUTES", 30),
    "refresh": ("REFRESH_TOKEN_EXPIRES_MINUTES", 720),
}

def create_token(user, token_type="access"):
    """Crea un JWT del tipo indicado ("access" o "refresh") y devuelve (token, vencimiento)."""
    config_key, default_minutes = TOKEN_TYPES[token_type]
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=current_app.config.get(config_key, default_minutes))
    payload = {
        "type": token_type,  # para que un refresh no sirva como access y viceversa
        # sub es el "subject": a quien identifica el token. En este caso, el id del usuario.
        "sub": str(user.user_id),
        # exp es el "expiration": momento en que expira el token. Se calcula sumando los minutos de expiración a la fecha actual.
        "exp": expires_at,
        "iat": now,  # issued at: momento en que se emitió el token
        "jti": uuid.uuid4().hex  # Identificador único del token
    }
    token = jwt.encode(payload, current_app.config["ACCESS_TOKEN_SECRET"], algorithm="HS256")
    return token, expires_at

def create_access_token(user):
    """Crea un token de acceso JWT para el usuario y su fecha de vencimiento."""
    return create_token(user, "access")

def create_refresh_token(user):
    """Crea un refresh token JWT para el usuario y su fecha de vencimiento."""
    return create_token(user, "refresh")

def decode_token(token, expected_type="access"):
    """Verifica firma, vencimiento y tipo, y devuelve el payload.
    Un token sin "type" (emitido antes del refresh) se trata como access.
    Lanza jwt.ExpiredSignatureError si expiró, jwt.InvalidTokenError si es inválido o de otro tipo."""
    payload = jwt.decode(token,
                         current_app.config["ACCESS_TOKEN_SECRET"],
                         algorithms=["HS256"],
                         options={"require": ["sub", "jti", "iat", "exp"]}) # con las claves que se mandaron cuando se creo el token
    if payload.get("type", "access") != expected_type:
        raise jwt.InvalidTokenError("Tipo de token incorrecto.")
    return payload

def decode_access_token(token):
    """Decodifica un token de acceso (rechaza los refresh)."""
    return decode_token(token, "access")

def decode_refresh_token(token):
    """Decodifica un refresh token (rechaza los de acceso)."""
    return decode_token(token, "refresh")