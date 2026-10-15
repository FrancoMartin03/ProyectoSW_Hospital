from flask import session

from src.core.services.userService import UserService


def sector_del_usuario():
    """Obtiene el sector del usuario logueado."""
    user_id = session.get('user_id')
    if not user_id:
        return None
    user = UserService.get_user_by_id(user_id)
    if not user:
        return None
    return user.sector_id