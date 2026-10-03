from src.core.database import db
from src.core.modelos.solicitudes import solicitudComida, menu, tipoMenu
from sqlalchemy import or_

class MealsService:

    @staticmethod
    def get_paginated_meals(page=1, per_page=25, filters=None):
        """obtengo meals autorizados aplicando filtros y combinandolos (máx 25 por página)"""

    @staticmethod
    def get_meals_by_id(person_id):
        """Obtengo meals por id ingresado"""

    @staticmethod
    def get_delivered_meals():
        """Obtengo meals entregadas"""

    @staticmethod
    def check_auth(solicitud_id):
        """Chequeo que una meal esté autorizada"""