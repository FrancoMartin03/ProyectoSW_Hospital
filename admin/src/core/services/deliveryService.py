from src.core.database import db
from src.core.modelos.entregas import entrega
from sqlalchemy import or_

class DeliveryService:

    @staticmethod
    def get_paginated_deliveries(page=1, per_page=25, filters=None):
        """Obtiene deliveries aplicando filtros combinados y paginación máx 25"""

    @staticmethod
    def create_delivery(data):
        """Crear nueva entrega"""
    
    @staticmethod
    def get_delivery_by_id(delivery_id):
        """Obtener entrega por id"""
        return db.session.get(entrega,delivery_id)

    @staticmethod
    def update_delivery_status(delivery_id, new_status):
        """Actualizar estado de entrega"""