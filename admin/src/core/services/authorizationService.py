from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, selectinload

from src.core.database import db
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.tipoComida_enum import TipoComida
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.tipoMenu import TipoMenu


class AuthorizationService:

    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None):
        """Devuelve pedidos paginados y aplica los filtros recibidos."""
        page = max(page or 1, 1)
        per_page = min(max(per_page or 25, 1), 100)
        filters = filters or {}
        conditions = []

        if filters.get("fecha_desde"):
            # append lo que hace es agregar una condición a los filtros de búsqueda para que filtre los pedidos por fecha. En este caso,
            # la fecha del pedido debe ser mayor o igual a la fecha desde que se recibe en los filtros
            conditions.append(Pedido.Fecha >= date.fromisoformat(filters["fecha_desde"])) #formisoformat convierte un string en formato ISO 8601 (YYYY-MM-DD) a un objeto date de Python
        if filters.get("fecha_hasta"):
            conditions.append(Pedido.Fecha <= date.fromisoformat(filters["fecha_hasta"]))


        # Filtrado por sector. El (filters.get("sector") or "") asegura que si no hay sector, se use un string vacío para evitar errores de NoneType.
        sector = (filters.get("sector") or "").strip() # El strip elimina espacios en blanco al inicio y al final del string, para evitar errores de búsqueda por espacios
        if sector:
            #si existe un Sector.nombre que coincida con el sector recibido en los filtros,
            #entonces lo agregamos a las condiciones de búsqueda (son AND implícitos en SQLAlchemy)
            #y usamos ilike para que la búsqueda sea case-insensitive y no haya problemas con mayúsculas y minúsculas
            conditions.append(Pedido.sector.has(Sector.nombre.ilike(f"%{sector}%"))) 


        estado = (filters.get("estado") or "").strip().upper() # el upper convierte el string a mayúsculas para que la búsqueda sea case-insensitive y coincida con los valores del enum EstadoPedido
        if estado:
            try:
                #si el estado no es CONFIRMADO, AUTORIZADO o RECHAZADO, va a tirar un KeyError y lo capturamos para devolver un ValueError
                conditions.append(Pedido.estado == EstadoPedido[estado])
            except KeyError as exc:
                raise ValueError("Estado inválido. Usá CONFIRMADO, AUTORIZADO o RECHAZADO.") from exc


        # Filtrado por tipo de comida. El or ""(filters.get("tipo_comida") or "")"" asegura que si no hay tipo de comida, se use un string vacío para evitar errores de NoneType.
        tipo_comida = (filters.get("tipo_comida") or "").strip()
        if tipo_comida:
            try:
                #si el tipo de comida no es uno de los valores del enum TipoComida, va a tirar un KeyError y lo capturamos para devolver un ValueError
                comida = TipoComida[tipo_comida.upper()]
            except KeyError:
                comida = next((item for item in TipoComida if item.value.casefold() == tipo_comida.casefold()), None)
            if comida is None:
                raise ValueError("Tipo de comida inválido.")
            conditions.append(Pedido.solicitudes.any(SolicitudComida.menu.has(Menu.tipoComida == comida)))

        # Filtrado por tipo de menú. El or ""(filters.get("tipo_menu") or "")"" asegura que si no hay tipo de menú, se use un string vacío para evitar errores de NoneType.
        tipo_menu = (filters.get("tipo_menu") or "").strip()
        if tipo_menu:
            # Filtrado por tipo de menú usando ilike para que sea case-insensitive y pueda buscar coincidencias parciales
            conditions.append(
                Pedido.solicitudes.any(
                    SolicitudComida.tipoMenu.has(TipoMenu.tipo.ilike(f"%{tipo_menu}%"))
                )
            )

        # Contamos el total de pedidos que cumplen con los filtros y obtenemos los pedidos paginados
        total = db.session.scalar(
            select(func.count()).select_from(Pedido).where(*conditions)
        ) or 0 # Si no hay pedidos que cumplan con los filtros, total será None, así que lo convertimos a 0

        # Obtenemos los pedidos con sus relaciones necesarias para mostrar en la vista, aplicando los filtros y la paginación
        pedidos = db.session.scalars(
            select(Pedido)
            .options(joinedload(Pedido.sector), selectinload(Pedido.solicitudes))
            .where(*conditions)
            .order_by(Pedido.Fecha.desc(), Pedido.pedido_id.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        ).all()

        # para cada pedido, calculamos el total de solicitudes y el total de solicitudes autorizadas
        for pedido in pedidos:
            pedido.total_solicitudes = len(pedido.solicitudes)
            pedido.total_autorizadas = sum(
                solicitud.autorizacion_id is not None for solicitud in pedido.solicitudes
            )

        return {
            "authorizations": pedidos,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (total + per_page - 1) // per_page,
            },
        }

    @staticmethod
    def get_request_detail(request_id: int):
        """Devuelve el DTO con el detalle de un pedido."""
        pedido = AuthorizationService._get_request_model(request_id)
        if pedido is None:
            raise ValueError("Pedido no encontrado.")

        return AuthorizationService.build_request_detail_dto(pedido)

    @staticmethod
    def authorize_request(request_id: int, user_id: int, decisions: list[dict]):
        # Para autorizar necesitamos el modelo Pedido, no el DTO de respuesta.
        pedido = AuthorizationService._get_request_model(request_id)

        # Validamos que el pedido exista y esté en estado CONFIRMADO, 
        # y que las decisiones sean válidas para las solicitudes del pedido.
        AuthorizationService.validate_request_status(pedido)
        
        #si no hay solicitudes en el pedido, no tiene sentido autorizarlo, así que lanzamos un ValueError
        solicitudes = list(pedido.solicitudes)
        if not solicitudes:
            raise ValueError("El pedido no tiene solicitudes para autorizar.")
        
        #Si hay solicitudes, validamos que las decisiones sean válidas para esas solicitudes
        AuthorizationService.validate_decisions(solicitudes, decisions)

        
        autorizacion = Autorizacion(
            resultado=any(decision["autorizada"] for decision in decisions),
            fechahora=datetime.now(),
            usuario_id=user_id,
            pedido_id=request_id,
        )
        autorizadas = AuthorizationService.apply_decisions(solicitudes, decisions, autorizacion)
        AuthorizationService.update_request(pedido, autorizacion, autorizadas)
        try:
            db.session.add(autorizacion)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return AuthorizationService.build_authorization_dto(autorizacion, pedido, autorizadas, solicitudes)

    @staticmethod
    def reject_request(request_id: int, user_id: int, decisions: list[dict] | None = None):
        # Para rechazar necesitamos el modelo Pedido, no el DTO de respuesta.
        pedido = AuthorizationService._get_request_model(request_id)
        AuthorizationService.validate_request_status(pedido)
        solicitudes = list(pedido.solicitudes)
        if decisions is None:
            decisions = [{"solicitud_id": item.solicitud_id, "autorizada": False} for item in solicitudes]
        AuthorizationService.validate_decisions(solicitudes, decisions)

        autorizacion = Autorizacion(
            resultado=False,
            fechahora=datetime.now(),
            usuario_id=user_id,
            pedido_id=request_id,
        )
        autorizadas = AuthorizationService.apply_decisions(solicitudes, decisions, autorizacion)
        AuthorizationService.update_request(pedido, autorizacion, autorizadas)
        try:
            db.session.add(autorizacion)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return AuthorizationService.build_authorization_dto(autorizacion, pedido, autorizadas, solicitudes)

    @staticmethod
    def validate_request_status(pedido: Pedido | None):
        if pedido is None:
            raise ValueError("Pedido no encontrado.")
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise ValueError("El pedido no está en estado CONFIRMADO.")


    #validar las decisiones recibidas para autorizar o rechazar un pedido, 
    # asegurando que haya una decisión para cada solicitud del pedido y que las decisiones sean válidas
    @staticmethod
    def validate_decisions(solicitudes: list[SolicitudComida], decisions: list[dict]):
        # si no es una lista, lanzamos un ValueError
        if not isinstance(decisions, list):
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")
        
        # obtenemos los ids de las solicitudes del pedido 
        # y los comparamos con los ids de las decisiones recibidas
        ids_solicitudes = {solicitud.solicitud_id for solicitud in solicitudes}
        if not ids_solicitudes and not decisions:
            return
        if not decisions:
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")

        # validamos que cada decisión tenga un solicitud_id y un valor booleano para autorizada,
        # y que el solicitud_id pertenezca al pedido
        decisiones_por_id = {}
        for decision in decisions:
            if not isinstance(decision, dict) or "solicitud_id" not in decision or "autorizada" not in decision:
                raise ValueError("Cada decisión debe incluir solicitud_id y autorizada.")
            solicitud_id = decision["solicitud_id"]
            if solicitud_id not in ids_solicitudes:
                raise ValueError(f"La solicitud {solicitud_id} no pertenece al pedido.")
            if not isinstance(decision["autorizada"], bool):
                raise ValueError("El campo autorizada debe ser true o false.")
            decisiones_por_id[solicitud_id] = decision["autorizada"]

        # validamos que haya una decisión para cada solicitud del pedido    
        if set(decisiones_por_id) != ids_solicitudes:
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")

    @staticmethod
    def apply_decisions(solicitudes, decisions, autorizacion):
        decisiones = {item["solicitud_id"]: item["autorizada"] for item in decisions}
        autorizadas = []

        #para cada solicitud del pedido, si la decisión es True, 
        # la asociamos a la autorización y la agregamos a la lista de autorizadas
        for solicitud in solicitudes:
            if decisiones[solicitud.solicitud_id]:
                solicitud.autorizacion = autorizacion
                autorizadas.append(solicitud)
            else:
                solicitud.autorizacion = None
        return autorizadas

    @staticmethod
    def update_request(pedido, autorizacion, autorizadas):
        aprobado = bool(autorizadas)
        pedido.estado = EstadoPedido.AUTORIZADO if aprobado else EstadoPedido.RECHAZADO
        autorizacion.resultado = aprobado

    @staticmethod
    def build_authorization_dto(autorizacion, pedido, autorizadas, solicitudes):
        from src.core.DTOs.authorization_dto import AutorizacionDTO, SolicitudDetalladaDTO

        dto = AutorizacionDTO()
        dto.resultado = "Autorizado" if autorizacion.resultado else "Rechazado"
        dto.fechahora = autorizacion.fechahora.strftime("%Y-%m-%d %H:%M:%S")
        dto.nombre_usuario = autorizacion.usuario.nombreCompleto
        dto.pedido_id = pedido.pedido_id
        dto.estado_pedido = pedido.estado.value
        dto.total_solicitudes = len(solicitudes)
        dto.total_autorizadas = len(autorizadas)
        dto.solicitudes_autorizadas = [
            SolicitudDetalladaDTO(
                solicitud_id=solicitud.solicitud_id,
                persona_dni=solicitud.persona.dni,
                persona_nombre=solicitud.persona.nombreCompleto,
                menu_nombre=solicitud.menu.tipoComida.value,
                tipo_menu_nombre=solicitud.tipoMenu.tipo,
                condicion=solicitud.condicion.value,
                autorizada=True,
            )
            for solicitud in autorizadas
        ]
        return dto

    @staticmethod
    def build_request_detail_dto(pedido: Pedido):
        from src.core.DTOs.authorization_dto import PedidoDetalleDTO, SolicitudDetalladaDTO

        solicitudes = [
            SolicitudDetalladaDTO(
                solicitud_id=solicitud.solicitud_id,
                persona_dni=solicitud.persona.dni,
                persona_nombre=solicitud.persona.nombreCompleto,
                menu_nombre=solicitud.menu.tipoComida.value,
                tipo_menu_nombre=solicitud.menu.tipoMenu.tipo,
                condicion=solicitud.condicion.value,
                autorizada=solicitud.autorizacion_id is not None,
            )
            for solicitud in pedido.solicitudes
        ]
        return PedidoDetalleDTO(
            pedido_id=pedido.pedido_id,
            fecha=pedido.Fecha.isoformat(),
            estado=pedido.estado.value,
            sector=pedido.sector.nombre,
            solicitudes=solicitudes,
        )

    @staticmethod
    def _get_request_model(request_id: int):
        """Obtiene el Pedido con las relaciones necesarias para trabajar con él."""
        return db.session.scalars(
            select(Pedido)
            .options(
                joinedload(Pedido.sector),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.persona),
                selectinload(Pedido.solicitudes)
                    .joinedload(SolicitudComida.menu)
                    .joinedload(Menu.tipoMenu),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.tipoMenu),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.autorizacion),
            )
            .where(Pedido.pedido_id == request_id)
        ).first()
    

