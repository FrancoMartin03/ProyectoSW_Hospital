from src.core.database import db
from src.core.modelos.solicitudes import solicitudComida, menu, tipoMenu
from sqlalchemy import or_, select

class MealsService:

    @staticmethod
    def get_paginated_meals(page=1, per_page=25, filters=None):
        """obtengo solicitudes de comida autorizadas aplicando filtros y combinandolos (máx 25 por página)"""
        filters = filters or {}
        if page < 1 or per_page < 1:
            raise ValueError("La página y el tamaño de página deben ser mayores que cero.")

        stmt = (
            select(solicitudComida) #Continuar con consulta para obtener solicitudes autorizadas
        )

    @staticmethod
    def get_meals_by_id(person_id):
        """Obtengo solicitudes de comida por id ingresado"""