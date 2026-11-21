from datetime import date
from math import ceil

from sqlalchemy import func, or_, select

from src.core.database import db
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.solicitud_enum import CondicionSolicitud, EstadoSolicitud
from src.core.enums.tipoComida_enum import TipoComida
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from src.core.modelos.entregas.entrega import Entrega
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.personas.persona import Persona
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.tipoMenu import TipoMenu


class MealsService:

    @staticmethod
    def _build_meals_query(filters=None):
        """Construye la consulta de comidas autorizadas y valida sus filtros."""
        filters = filters or {}
        fecha = filters.get("fecha") or filters.get("fecha_autorizada")
        fecha_desde = (filters.get("fecha_desde") or "").strip()
        fecha_hasta = (filters.get("fecha_hasta") or "").strip()
        dni = (filters.get("dni") or "").strip()
        nombre_apellido = (
            filters.get("nombre_apellido") or filters.get("nya") or ""
        ).strip()
        sector = filters.get("sector")
        tipo_comida = (filters.get("tipo_comida") or "").strip()
        tipo_menu = (filters.get("tipo_menu") or "").strip()
        condicion = (filters.get("condicion") or "").strip()
        estado = (filters.get("estado") or "").strip()
        include_rejected = filters.get("include_rejected", False)

        if sector == "":
            sector = None

        if bool(fecha_desde) != bool(fecha_hasta):
            raise ValueError("Se deben especificar ambas fechas del período.")
        if fecha and (fecha_desde or fecha_hasta):
            raise ValueError("No se puede combinar una fecha única con un período.")

        if not any((
            fecha,
            fecha_desde,
            dni,
            nombre_apellido,
            sector is not None,
            tipo_comida,
            tipo_menu,
            condicion,
            estado,
        )):
            raise ValueError("Debe especificar al menos un filtro para consultar las comidas autorizadas.")

        if fecha:
            try:
                fecha = date.fromisoformat(fecha)
            except (TypeError, ValueError) as error:
                raise ValueError("La fecha debe tener el formato AAAA-MM-DD.") from error

        if fecha_desde:
            try:
                fecha_desde = date.fromisoformat(fecha_desde)
                fecha_hasta = date.fromisoformat(fecha_hasta)
            except (TypeError, ValueError) as error:
                raise ValueError("Las fechas deben tener el formato AAAA-MM-DD.") from error
            if fecha_desde > fecha_hasta:
                raise ValueError("La fecha desde no puede ser posterior a la fecha hasta.")

        if sector is not None:
            try:
                sector = int(sector)
            except (TypeError, ValueError) as error:
                raise ValueError("El sector seleccionado no es válido.") from error
            if sector < 1:
                raise ValueError("El sector seleccionado no es válido.")

        if tipo_comida:
            try:
                tipo_comida = TipoComida(tipo_comida)
            except (TypeError, ValueError) as error:
                raise ValueError("El tipo de comida seleccionado no es válido.") from error

        if tipo_menu:
            try:
                tipo_menu = TipoMenuEnum(tipo_menu)
            except (TypeError, ValueError) as error:
                raise ValueError("El tipo de menú seleccionado no es válido.") from error

        if condicion:
            try:
                condicion = CondicionSolicitud(condicion)
            except (TypeError, ValueError) as error:
                raise ValueError("La condición seleccionada no es válida.") from error

        if estado:
            try:
                estado = EstadoPedido(estado)
            except (TypeError, ValueError) as error:
                raise ValueError("El estado seleccionado no es válido.") from error

        entrega_vinculada = select(Entrega.entrega_id).where(
            or_(
                Entrega.solicitud_id == SolicitudComida.solicitud_id,
                (
                    Entrega.solicitud_id.is_(None)
                    & (Entrega.autorizacion_id == SolicitudComida.autorizacion_id)
                    & (Entrega.persona_dni == SolicitudComida.persona_dni)
                ),
            )
        ).exists()

        request_states = [EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA]
        order_states = [EstadoPedido.AUTORIZADO]
        if include_rejected:
            request_states.append(EstadoSolicitud.RECHAZADA)
            order_states.append(EstadoPedido.RECHAZADO)

        stmt = (
            select(
                SolicitudComida.solicitud_id.label("solicitud_id"),
                Persona.dni.label("dni"),
                Persona.nombreCompleto.label("nombre_apellido"),
                Sector.nombre.label("sector"),
                Pedido.Fecha.label("fecha"),
                Menu.tipoComida.label("tipo_comida"),
                TipoMenu.tipo.label("tipo_menu"),
                SolicitudComida.estado.label("estado_solicitud"),
                or_(
                    SolicitudComida.estado == EstadoSolicitud.ENTREGADA,
                    entrega_vinculada,
                ).label("entregada"),
            )
            .select_from(SolicitudComida)
            .join(SolicitudComida.pedido)
            .join(SolicitudComida.autorizacion, isouter=include_rejected)
            .join(SolicitudComida.persona)
            .join(SolicitudComida.menu)
            .join(SolicitudComida.tipoMenu)
            .join(Pedido.sector)
            .where(
                Pedido.estado.in_(order_states),
                SolicitudComida.estado.in_(request_states),
            )
        )

        if fecha:
            stmt = stmt.where(Pedido.Fecha == fecha)
        elif fecha_desde:
            stmt = stmt.where(Pedido.Fecha.between(fecha_desde, fecha_hasta))
        if dni:
            stmt = stmt.where(Persona.dni == dni)
        if nombre_apellido:
            stmt = stmt.where(Persona.nombreCompleto.ilike(f"%{nombre_apellido}%"))
        if sector is not None:
            stmt = stmt.where(Pedido.sector_id == sector)
        if tipo_comida:
            stmt = stmt.where(Menu.tipoComida == tipo_comida)
        if tipo_menu:
            stmt = stmt.where(TipoMenu.tipo == tipo_menu)
        if condicion:
            stmt = stmt.where(SolicitudComida.condicion == condicion)
        if estado:
            stmt = stmt.where(Pedido.estado == estado)

        return stmt

    @staticmethod
    def _serialize_meals(items, include_status=False):
        meals = []
        for item in items:
            serialized_item = dict(item)
            if not include_status:
                serialized_item.pop("estado_solicitud", None)
            meal = {
                **serialized_item,
                "fecha": item["fecha"].isoformat(),
                "tipo_comida": item["tipo_comida"].value,
                "tipo_menu": item["tipo_menu"].value,
                "entregada": bool(item["entregada"]),
            }
            if include_status:
                meal["estado_solicitud"] = item["estado_solicitud"].value
            meals.append(meal)
        return meals

    @staticmethod
    def get_paginated_meals(page=1, per_page=25, filters=None):
        """Obtiene comidas autorizadas y su estado de entrega aplicando filtros."""
        if page < 1 or per_page < 1:
            raise ValueError("La página y el tamaño de página deben ser mayores que cero.")

        stmt = MealsService._build_meals_query(filters)
        count_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
        total = db.session.scalar(count_stmt) or 0
        items = db.session.execute(
            stmt.order_by(Pedido.Fecha.desc(), Persona.nombreCompleto, SolicitudComida.solicitud_id)
            .offset((page - 1) * per_page)
            .limit(per_page)
        ).mappings().all()

        return {
            "total": total,
            "pages": ceil(total / per_page) if total else 1,
            "current_page": page,
            "per_page": per_page,
            "solicitudesComida": MealsService._serialize_meals(items),
        }

    @staticmethod
    def get_all_meals(filters=None):
        """Obtiene todas las comidas autorizadas que coinciden con los filtros."""
        stmt = MealsService._build_meals_query(filters)
        items = db.session.execute(
            stmt.order_by(
                Pedido.Fecha.desc(),
                Persona.nombreCompleto,
                SolicitudComida.solicitud_id,
            )
        ).mappings().all()
        return MealsService._serialize_meals(items, include_status=True)

    @staticmethod
    def get_sectors():
        """Devuelve los sectores disponibles."""
        stmt = select(Sector).order_by(Sector.nombre.asc())
        return db.session.scalars(stmt).all()

    @staticmethod
    def get_meals_by_id(dni, fecha=None):
        """Obtiene una persona y sus solicitudes autorizadas para una fecha."""
        persona = db.session.get(Persona, dni)
        if persona is None:
            return None

        if not fecha:
            fecha = date.today()
        else:
            try:
                fecha = date.fromisoformat(fecha)
            except (TypeError, ValueError) as error:
                raise ValueError("La fecha debe tener el formato AAAA-MM-DD.") from error

        entrega_vinculada = select(Entrega.entrega_id).where(
            or_(
                Entrega.solicitud_id == SolicitudComida.solicitud_id,
                (
                    Entrega.solicitud_id.is_(None)
                    & (Entrega.autorizacion_id == SolicitudComida.autorizacion_id)
                    & (Entrega.persona_dni == SolicitudComida.persona_dni)
                ),
            )
        ).exists()

        stmt = (
            select(
                SolicitudComida.solicitud_id.label("solicitud_id"),
                Pedido.Fecha.label("fecha"),
                Menu.tipoComida.label("tipo_comida"),
                TipoMenu.tipo.label("tipo_menu"),
                or_(
                    SolicitudComida.estado == EstadoSolicitud.ENTREGADA,
                    entrega_vinculada,
                ).label("entregada"),
            )
            .select_from(SolicitudComida)
            .join(SolicitudComida.pedido)
            .join(SolicitudComida.autorizacion)
            .join(SolicitudComida.menu)
            .join(SolicitudComida.tipoMenu)
            .where(
                SolicitudComida.persona_dni == dni,
                Pedido.Fecha == fecha,
                Pedido.estado == EstadoPedido.AUTORIZADO,
                SolicitudComida.estado.in_(
                    [EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA]
                ),
            )
            .order_by(Menu.tipoComida, TipoMenu.tipo)
        )
        items = db.session.execute(stmt).mappings().all()

        return {
            "persona": persona,
            "fecha": fecha.isoformat(),
            "solicitudes": [
                {
                    **dict(item),
                    "fecha": item["fecha"].isoformat(),
                    "tipo_comida": item["tipo_comida"].value,
                    "tipo_menu": item["tipo_menu"].value,
                    "entregada": bool(item["entregada"]),
                }
                for item in items
            ],
        }
