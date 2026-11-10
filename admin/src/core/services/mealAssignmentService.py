"""Consulta compartida entre Autorizaciones y Pedidos: qué comidas ya tiene asignadas cada persona.

Está aparte para que Pedidos la use sin depender del service de autorizaciones, y para que
los dos módulos respondan con la misma consulta.
"""
from datetime import date

from sqlalchemy import select

from src.core.database import db
from src.core.enums.solicitud_enum import EstadoSolicitud
from src.core.enums.tipoComida_enum import TipoComida
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida

# Una comida rechazada (no autorizada, o de un pedido rechazado) no cuenta como asignada.
ESTADOS_VIGENTES = (EstadoSolicitud.PENDIENTE, EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA)


class MealAssignmentService:
    """Consulta si una persona ya tiene una comida asignada en el pedido de algún sector."""

    @staticmethod
    def find_assigned_meals(dnis, fechas, tipo_comida: TipoComida, excluir_sector_id: int | None = None) -> dict:
        """Devuelve {(dni, fecha): {"sector_id", "sector", "pedido_id", "solicitud_id"}} para las comidas vigentes.

        Una sola consulta para todos los DNI y todas las fechas. Solo aparecen los pares que
        tienen la comida. excluir_sector_id deja afuera los pedidos de ese sector.
        """
        dnis, fechas = set(dnis), set(fechas)
        if not dnis or not fechas:
            return {}

        consulta = (
            select(SolicitudComida.solicitud_id, SolicitudComida.persona_dni, Pedido.Fecha,
                   Pedido.pedido_id, Sector.sector_id, Sector.nombre)
            .join(Pedido, Pedido.pedido_id == SolicitudComida.pedido_id)
            .join(Sector, Sector.sector_id == Pedido.sector_id)
            .join(Menu, Menu.menu_id == SolicitudComida.menu_id)
            .where(
                SolicitudComida.persona_dni.in_(dnis),
                Pedido.Fecha.in_(fechas),
                Menu.tipoComida == tipo_comida,
                SolicitudComida.estado.in_(ESTADOS_VIGENTES),
            )
            .order_by(SolicitudComida.solicitud_id)
        )
        if excluir_sector_id is not None:
            consulta = consulta.where(Pedido.sector_id != excluir_sector_id)

        asignadas = {}
        for fila in db.session.execute(consulta):
            # Si hubiera más de una, se informa la primera que se cargó.
            asignadas.setdefault((fila.persona_dni, fila.Fecha), {
                "sector_id": fila.sector_id,
                "sector": fila.nombre,
                "pedido_id": fila.pedido_id,
                "solicitud_id": fila.solicitud_id,
            })
        return asignadas

    @staticmethod
    def find_assigned_meal(dni: str, fecha: date, tipo_comida: TipoComida,
                           excluir_sector_id: int | None = None) -> dict | None:
        """Versión de a uno, para Pedidos. Devuelve la comida vigente o None. Llama a find_assigned_meals."""
        return MealAssignmentService.find_assigned_meals(
            [dni], [fecha], tipo_comida, excluir_sector_id
        ).get((dni, fecha))
