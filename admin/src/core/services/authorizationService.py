from sqlalchemy import select

from src.core.enums.pedido_enum import EstadoPedido
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.database import db
from datetime import datetime
from flask import jsonify, request, Blueprint, render_template, redirect, url_for, session, flash


class AuthorizationService:

    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None):
        "Lista pedidos pendientes, autorizados o rechazados"
        consulta = (
            select(Pedido)
        )


    @staticmethod
    def get_request_detail(request_id: int):
        "Obtiene un pedido con sus solicitudes y datos de autorización"
        pedido = db.session.scalar(
            select(Pedido)
            .where(Pedido.pedido_id == request_id)
        )
        return pedido

    @staticmethod
    def authorize_request(request_id: int, user_id: int, decisions: list[dict[int | bool]]):
        """        
        Autoriza nominadamente las solicitudes de un pedido.
        """
        # Validamos que el pedido exista y esté en estado CONFIRMADO
        pedido = AuthorizationService.get_request_detail(request_id)        
        AuthorizationService.validate_request_status(pedido)

        # Validamos que las decisiones coincidan con las solicitudes del pedido
        solicitudes = AuthorizationService.get_request_solicitudes(request_id)
        AuthorizationService.validate_decisions(solicitudes, decisions)

        #creamos una autorización que vamos a asignar a cada solicitud autorizada.
        #Verificar si esto corresponde, ya que serán muchas solicitudes asociadas a la misma autorización
        #Y si se rechaza una solicitud, no tendrá autorización asociada.
        autorizacion = Autorizacion(
            resultado=True,
            fechahora=datetime.now(),
            usuario_id=user_id,
            pedido_id=request_id
        )

        # Aplicamos las decisiones a las solicitudes (Asociaomos o no la solicitud a la autorización creada)
        autorizadas = AuthorizationService.apply_decisions(solicitudes, decisions, autorizacion)

        # Actualizamos el estado del pedido y de la autorización según las solicitudes autorizadas
        AuthorizationService.update_request(pedido,autorizacion,autorizadas)


        try:
            db.session.add(autorizacion) # hacemos un add de la autorización para que se guarde en la base de datos
            db.session.commit() # hacemos commit de la transacción para que se guarden los cambios en la base de datos
        except Exception as e:
            db.session.rollback()
            raise e

        return AuthorizationService.build_authorization_dto(autorizacion, pedido, autorizadas, solicitudes)


    # Queremos que sea igual al autorizado, pero con estado rechazado, porque nos importa el historial.
    # Y un pedido rechazado, podría tener tranquilamente solicitudes autorizadas, pero el pedido en sí no se autoriza por X razón
    # Y para poder rechazar el pedido manualmente completo, sin importar las solicitudes, usamos este método.
    @staticmethod
    def reject_request(request_id: int, user_id: int, decisions: list[dict[int | bool]]):
        # Validamos que el pedido exista y esté en estado CONFIRMADO
        pedido = AuthorizationService.get_request_detail(request_id)        
        AuthorizationService.validate_request_status(pedido)

        # Validamos que las decisiones coincidan con las solicitudes del pedido
        solicitudes = AuthorizationService.get_request_solicitudes(request_id)
        AuthorizationService.validate_decisions(solicitudes, decisions)

        #creamos una autorización que vamos a asignar a cada solicitud autorizada.
        #Verificar si esto corresponde, ya que serán muchas solicitudes asociadas a la misma autorización
        #Y si se rechaza una solicitud, no tendrá autorización asociada.
        autorizacion = Autorizacion(
            resultado=False,
            fechahora=datetime.now(),
            usuario_id=user_id,
            pedido_id=request_id
        )

        # Aplicamos las decisiones a las solicitudes (Asociaomos o no la solicitud a la autorización creada)
        autorizadas = AuthorizationService.apply_decisions(solicitudes, decisions, autorizacion)

        # Actualizamos el estado del pedido y de la autorización según las solicitudes autorizadas
        AuthorizationService.update_request(pedido,autorizacion,autorizadas)

        try:
            db.session.add(autorizacion) # hacemos un add de la autorización para que se guarde en la base de datos
            db.session.commit() # hacemos commit de la transacción para que se guarden los cambios en la base de datos
        except Exception as e:
            db.session.rollback()
            raise e

        return AuthorizationService.build_authorization_dto(autorizacion, pedido, autorizadas, solicitudes)


    ################################ Métodos complementarios ################################
    @staticmethod
    def validate_request_status(pedido: Pedido):
        if pedido is None:
            raise ValueError("Pedido no encontrado")
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise ValueError("El pedido no está en estado CONFIRMADO")

    @staticmethod
    def get_request_solicitudes(request_id: int):
        "Obtiene las solicitudes de un pedido"
        solicitudes = db.session.scalars(
            select(SolicitudComida)
            .where(SolicitudComida.pedido_id == request_id)
        ).all()
        return solicitudes

    @staticmethod
    def validate_decisions(solicitudes: list[SolicitudComida], decisions: list[dict[int | bool]]):

        # solo pueden autorizarse solicitudes que pertenezcan al pedido
        ids_del_pedido = {
            solicitud.solicitud_id
            for solicitud in solicitudes
        }

        for decision in decisions:
            if decision["solicitud_id"] not in ids_del_pedido:
                raise ValueError(f"La solicitud {decision['solicitud_id']} no pertenece al pedido")

        #Si termina el for sin levantar error, entonces son todas válidas. No necesito retornar nada.

    #conviene pasar los parámetros con el tipo especificado, o no? Yo diría que sí, para que quede más claro qué se espera de cada parámetro.

    @staticmethod
    def apply_decisions(solicitudes, decisions, autorizacion):
        solicitudes_por_id = {
            solicitud.solicitud_id: solicitud 
            for solicitud in solicitudes
        }

        autorizadas = []


        for decision in decisions:
            #para cada decision, obtengo el id de la solicitud correspondiente y actualizo su estado
            solicitud = solicitudes_por_id[decision["solicitud_id"]] #solicitud es un objeto de tipo SolicitudComida
            if decision["autorizada"]:
                solicitud.autorizacion = autorizacion #si la solicitud es autorizada, le asigno la autorizacion creada anteriormente
                autorizadas.append(solicitud)#y agrego la solicitud a la lista de autorizadas que vamos a devolver
            else:
                solicitud.autorizacion = None #si la solicitud no es autorizada, le asigno None a la autorizacion por la cardinalidad (0,1)

        return autorizadas

    @staticmethod
    def update_request(pedido: Pedido, autorizacion: Autorizacion, autorizadas: list[SolicitudComida]):
        #la autorización se pasa por referencia, por eso no hace falta retornarla.
        if len(autorizadas) > 0:
            pedido.estado = EstadoPedido.AUTORIZADO
            autorizacion.resultado = True
        else:
            pedido.estado = EstadoPedido.RECHAZADO
            autorizacion.resultado = False

    @staticmethod
    def build_authorization_dto(autorizacion: Autorizacion, pedido: Pedido, autorizadas: list[SolicitudComida], solicitudes: list[SolicitudComida]):
        "Construye un DTO con la información de la autorización y las solicitudes autorizadas"
        from src.core.DTOs.authorization_dto import AutorizacionDTO, SolicitudDetalladaDTO

        dto = AutorizacionDTO()
        dto.resultado = "Autorizado" if autorizacion.resultado else "Rechazado"
        dto.fechahora = autorizacion.fechahora.strftime("%Y-%m-%d %H:%M:%S")
        dto.nombre_usuario = autorizacion.usuario.nombre
        dto.pedido_id = pedido.pedido_id
        dto.estado_pedido = pedido.estado.value
        dto.total_solicitudes = len(solicitudes)
        dto.total_autorizadas = len(autorizadas)
        dto.solicitudes_autorizadas = [
            SolicitudDetalladaDTO(
                solicitud_id=solicitud.solicitud_id,
                persona_dni=solicitud.persona.dni,
                persona_nombre=solicitud.persona.nombre,
                menu_nombre=solicitud.menu.nombre,
                tipo_menu_nombre=solicitud.tipoMenu.nombre,
                condicion=solicitud.condicion.value,
                autorizada=True
            )
            for solicitud in autorizadas
        ]

        return dto
