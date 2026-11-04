from datetime import date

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
from src.core.enums.solicitud_enum import EstadoSolicitud
from src.core.utils.time import now_local


class AuthorizationService:

# El controlador para autorizar solicitudes debería validar como mínimo:

# Que el cuerpo sea JSON.
# Que decisions sea una lista.
# Que cada elemento sea un objeto.
# Que tenga solicitud_id.
# Que tenga cantidad_autorizada.
# Que cantidad_autorizada sea un entero mayor o igual a cero.
# Que autorizada sea booleano, si se mantiene ese campo.
# Que no haya solicitudes repetidas en la misma petición.
# La validación detallada de pertenencia al pedido debe permanecer en el servicio, no únicamente en el controlador.

    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None):
           """Devuelve pedidos paginados y aplica los filtros recibidos."""
           page = max(page or 1, 1)
           per_page = min(max(per_page or 25, 1), 100)
           filters = filters or {}
           conditions = []
   
           # Aplicamos los filtros a la consulta, los parametros van por referencia, por eso no hace falta asignar el resultado a una variable
           AuthorizationService.get_filters_conditions(conditions, filters)
   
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
                   solicitud.estado == EstadoSolicitud.AUTORIZADA
                     for solicitud in pedido.solicitudes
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
    def get_request_detail(request_id: int, filters=None):

        filters = filters or {}

        pedido = AuthorizationService._get_request_model(request_id)
        AuthorizationService.validate_request_exists(pedido)

        solicitudes = list(pedido.solicitudes)

        if filters.get("tipo_comida"):
            tipo_comida = filters["tipo_comida"].strip().casefold()
            solicitudes = [
                solicitud
                for solicitud in solicitudes
                if solicitud.menu.tipoComida.value.casefold() == tipo_comida
                or solicitud.menu.tipoComida.name.casefold() == tipo_comida
            ]
        if filters.get("tipo_menu"):
            tipo_menu = filters["tipo_menu"].strip().casefold()
            solicitudes = [
                solicitud
                for solicitud in solicitudes
                if solicitud.tipoMenu.tipo.value.casefold() == tipo_menu
                or solicitud.tipoMenu.tipo.name.casefold() == tipo_menu
            ]

        return AuthorizationService.build_request_detail_dto(pedido, solicitudes)

    @staticmethod
    def authorize_request(request_id: int, user_id: int, decisions: list[dict]):
        # Para autorizar necesitamos el modelo Pedido
        pedido = AuthorizationService._get_request_model(request_id)

        # Validamos que el pedido exista y esté en estado CONFIRMADO,
        # y que las decisiones sean válidas para las solicitudes del pedido.
        AuthorizationService.validate_request_status(pedido)
        
        #si no hay solicitudes en el pedido, no tiene sentido autorizarlo, así que lanzamos un ValueError
        solicitudes = list(pedido.solicitudes)
        if not solicitudes:
            raise ValueError("El pedido no tiene solicitudes para autorizar.")
        
        #Si hay solicitudes, validamos que las decisiones sean válidas para esas solicitudes: que haya una decisión para cada solicitud y que las decisiones sean booleanas.
        AuthorizationService.validate_decisions(solicitudes, decisions)

        
        autorizacion = Autorizacion(
            resultado=any(decision["autorizada"] for decision in decisions),
            fechahora=now_local(),
            usuario_id=user_id,
            pedido_id=request_id,
        )
        # Aplicamos las decisiones a las solicitudes, asociando las autorizadas a la autorización y dejando las rechazadas sin autorización.
        autorizadas = AuthorizationService.apply_decisions(solicitudes, decisions, autorizacion)
        # Actualizamos el estado del pedido según si hay solicitudes autorizadas o no, y guardamos la autorización en la base de datos.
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
        # Se obtiene el pedido.
        pedido = AuthorizationService._get_request_model(request_id)
        # Se verifica que esté CONFIRMADO.
        AuthorizationService.validate_request_status(pedido)
        
        # Se obtienen todas sus solicitudes.
        solicitudes = list(pedido.solicitudes)
        #si no hay solicitudes en el pedido, error
        if not solicitudes:
            raise ValueError("El pedido no tiene solicitudes para rechazar.")

        #Creamos una autorización con resultado rechazado para asignar al pedido con una Autorizacion
        autorizacion = Autorizacion(
            resultado=False,
            fechahora=now_local(),
            usuario_id=user_id,
            pedido_id=request_id,
        )

        # Se generan decisiones negativas para todas.
        rechazadas = AuthorizationService.reject_all_solicitations(solicitudes)
        #modificamos el estado del pedido a RECHAZADO y guardamos la autorización en la base de datos.
        pedido.estado = EstadoPedido.RECHAZADO
        autorizacion.resultado = False 

        
        try:
            db.session.add(autorizacion)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return AuthorizationService.build_authorization_dto(autorizacion, pedido, rechazadas, solicitudes)










    ############################## Métodos auxiliares privados ##############################
    #########################################################################################

    @staticmethod
    def get_filters_conditions(conditions=[], filters=None):
           if filters.get("fecha_desde"):
               # append lo usamos para no tener que hacer un if else gigante, si no hay fecha_desde no hace nada
               conditions.append(Pedido.Fecha >= date.fromisoformat(filters["fecha_desde"]))
           if filters.get("fecha_hasta"):
               conditions.append(Pedido.Fecha <= date.fromisoformat(filters["fecha_hasta"]))
   
           # Filtrado por sector y estado
           sector = (filters.get("sector") or "").strip()
           if sector:
               conditions.append(Pedido.sector.has(Sector.nombre.ilike(f"%{sector}%")))
   
           estado = (filters.get("estado") or "").strip().upper()
           if estado:
               try:
                   #si el estado no es CONFIRMADO, AUTORIZADO o RECHAZADO, va a tirar un KeyError y lo capturamos para devolver un ValueError
                   conditions.append(Pedido.estado == EstadoPedido[estado])
               except KeyError as exc:
                   raise ValueError("Estado inválido. Usá CONFIRMADO, AUTORIZADO o RECHAZADO.") from exc
   
    # Si el pedido no existe o no está CONFIRMADO, lanzamos excepción para que el controlador devuelva un error 404 o 400 según corresponda
    @staticmethod
    def validate_request_status(pedido: Pedido | None):
        AuthorizationService.validate_request_exists(pedido)
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise ValueError("El pedido no está en estado CONFIRMADO.")

    @staticmethod
    def validate_request_exists(pedido: Pedido | None):
        if pedido is None:
            raise ValueError("Pedido no encontrado.")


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
        # si no hay solicitudes ni decisiones, no hacemos nada, porque no hay nada que validar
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

    #rechazar todas las solicitudes
    @staticmethod
    def reject_all_solicitations(solicitudes: list[SolicitudComida]):
        for solicitud in solicitudes:
            solicitud.autorizacion = None
            solicitud.estado = EstadoSolicitud.RECHAZADA
        return solicitudes

    #aplicamos cada decision validada (que sean booleanas y pertenezcan al pedido) a cada solicitud del pedido.
    @staticmethod
    def apply_decisions(solicitudes, decisions, autorizacion):
        decisiones = {item["solicitud_id"]: item["autorizada"] for item in decisions}
        autorizadas = []

        #para cada solicitud del pedido, si la decisión es True, 
        # la asociamos a la autorización y la agregamos a la lista de autorizadas
        for solicitud in solicitudes:
            if decisiones[solicitud.solicitud_id]:
                solicitud.autorizacion = autorizacion
                solicitud.estado = EstadoSolicitud.AUTORIZADA
                autorizadas.append(solicitud)
            else:
                solicitud.autorizacion = None
                solicitud.estado = EstadoSolicitud.RECHAZADA

        return autorizadas

    @staticmethod
    def update_request(pedido, autorizacion, autorizadas):
        #autorizadas es la lista de solicitudes proveniente de apply_decisions, que contiene las solicitudes que fueron autorizadas y las que no tienen su campo en None.
        estaAprobado = bool(autorizadas) # bool(autorizadas) devuelve True si hay al menos una solicitud autorizada, False si no hay ninguna.
        pedido.estado = EstadoPedido.AUTORIZADO if estaAprobado else EstadoPedido.RECHAZADO
        autorizacion.resultado = estaAprobado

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
                tipo_menu_nombre=solicitud.tipoMenu.tipo.value,
                condicion=solicitud.condicion.value if solicitud.condicion else None,
                autorizada=True,
            )
            for solicitud in autorizadas
        ]
        return dto

    @staticmethod
    def build_request_detail_dto(pedido: Pedido, solicitudes = None):
        from src.core.DTOs.authorization_dto import PedidoDetalleDTO, SolicitudDetalladaDTO
        if solicitudes is None: # si no se pasan solicitudes, las obtenemos del pedido
            solicitudes = list(pedido.solicitudes)
        solicitudes = [
            SolicitudDetalladaDTO(
                solicitud_id=solicitud.solicitud_id,
                persona_dni=solicitud.persona.dni,
                persona_nombre=solicitud.persona.nombreCompleto,
                menu_nombre=solicitud.menu.tipoComida.value,
                tipo_menu_nombre=solicitud.tipoMenu.tipo.value,
                condicion=solicitud.condicion.value if solicitud.condicion else None,
                autorizada=solicitud.estado == EstadoSolicitud.AUTORIZADA
            )
            for solicitud in solicitudes
        ]
        return PedidoDetalleDTO(
            pedido_id=pedido.pedido_id,
            fecha=pedido.Fecha.isoformat(),
            estado=pedido.estado.value,
            sector=pedido.sector.nombre,
            solicitudes=solicitudes,
        )

    # obtiene un pedido con todas las relaciones necesarias para trabajar con él, incluyendo sector, solicitudes, persona, menú, tipo de menú y autorización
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
    
