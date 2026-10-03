from select import select

from core.enums.pedido_enum import EstadoPedido
from core.modelos.pedidos.pedido import Pedido
from core.modelos.solicitudes.solicitudComida import SolicitudComida
from core.modelos.autorizaciones.autorizacion import Autorizacion
from core.database import db
from datetime import datetime
from flask import jsonify, request, Blueprint, render_template, redirect, url_for, session, flash


class AuthorizationService:

    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None):
        "Lista pedidos pendientes, autorizados o rechazados"

    @staticmethod
    def get_request_detail(request_id: int):
        "Obtiene un pedido con sus solicitudes y datos de autorización"

    @staticmethod
    def authorize_request(request_id: int, user_id: int, decisions: dict):
        "Recibe un listado de solicitudes nominadas indicando cuáles quedan autorizadas y cuáles no"
        # Una llamada sería: 
        # AuthorizationService.authorize_request(
        #   request_id=1, -> Qué pedido estoy autorizando
        #   user_id=1, -> Qué usuario del ServicioAlimentación está autorizando
        #   decisions={"solicitud_id": 1, "autorizada": True, -> Qué solicitudes de comida dentro del pedido están autorizadas  
        #              "solicitud_id": 2, "autorizada": False},
        #              "solicitud_id": 3, "autorizada": True})

        #Buscamos el pedido usando ORM, y consultamos si está confirmado, si no devuelve None y tiramos error
        consulta = (
            select(Pedido)
            .where(Pedido.pedido_id == request_id) and Pedido.estado == EstadoPedido.CONFIRMADO
        )
        pedido = db.session.scalar(consulta) #Acá estoy usando el ORM y el controlador lo vamos a usar para saber quien está logueado.
        if pedido is None:
            raise ValueError(f"No se encontró el pedido con ID {request_id} o no está en estado CONFIRMADO")

        #Obtenemos todas las solicitudes del pedido 
        consulta_solicitudes = (
            select(SolicitudComida)
            .where(SolicitudComida.pedido_id == request_id)
        )
        solicitudes = db.session.scalars(consulta_solicitudes).all()

        #Armamos un diccionaro (map) de todas las solicitudes que tengan el mismo ID de pedido
        #para encontrarlas rápido por ID.
        solicitudes_por_id = {
            solicitud.solicitud_id: solicitud #esto es como hacer un map de solicitud_id a solicitud, para poder acceder rápidamente a la solicitud correspondiente 
            for solicitud in solicitudes # en lenguaje natural significa "para cada solicitud en la lista de solicitudes, crea una entrada en el diccionario donde la clave es el ID de la solicitud y el valor es la propia solicitud"
        }

        #Los ids recibidos en decisions deberían tener el mismo tamaño que
        #los ids de las solicitudes del pedido, para asegurarnos de que 
        # se haya tomado una decisión para cada solicitud.
        ids_recibidos = {
            decision["solicitud_id"] #para cada decisión en la lista de decisiones, obtenemos el ID de la solicitud correspondiente
            for decision in decisions #las decisions las manda el controller, que las recibe del front
        }

        #Verificamos que los ids del pedido coincidan con la cantidad de solicitudes recibidas, para asegurarnos de que se haya tomado una decisión para cada solicitud.
        ids_del_pedido = set(solicitudes_por_id.keys()) 
        if ids_recibidos != ids_del_pedido: 
            raise ValueError("Debe indicarse una decisión para cada solicitud del pedido")

        #Creamos la autorización gral del pedido
        autorizacion = Autorizacion(
            resultado=False,  # Inicialmente asumimos que no hay autorizaciones
            fechahora=datetime.now(),
            solicitud_id=None,  # No vinculamos a una solicitud específica
            usuario_id=user_id
        )

        db.session.add(autorizacion) # No hacemos commit 
        db.session.flush()  # Esto es para obtener el ID de la autorización antes de hacer commit
        # flush sirve para simular un commit y asi poder obtener un id de la autorización antes de hacer commit, para poder usarlo en las solicitudes

        cantidad_autorizadas = 0

        #Vamos a procesar cada decision nominadamente
        for decision in decisions:
            solicitud_id = decision["solicitud_id"] # esto es el id de la solicitud que estamos procesando
            esta_autorizada = decision["autorizada"] # esto es un booleano que indica si la solicitud está autorizada o no

            solicitud = solicitudes_por_id[solicitud_id] # obtenemos la solicitud correspondiente al id de la decision

            #esta validacion tambien evita autorizar solicitudes de otro pedido
            if solicitud is None: #Podria ser none si el id de la solicitud no existe o no pertenece al pedido que estamos autorizando
                db.session.rollback()  # Rollback en caso de error
                raise ValueError(f"No se encontró la solicitud con ID {solicitud_id} para el pedido {request_id}")

            if esta_autorizada:
                solicitud.autorizacion_id = autorizacion.autorizacion_id #esto es para vincular la solicitud con la autorización que acabamos de crear
                cantidad_autorizadas += 1
            else:
                solicitud.autorizacion_id = None  # No vinculamos la solicitud con la autorización si no está autorizada.
                # Esto representa (0,1) de la relación SolicitudComida -> Autorizacion. 

        #determiar resultado global
        if cantidad_autorizadas > 0:
            autorizacion.resultado = True
            pedido.estado = EstadoPedido.AUTORIZADO
        else:
            autorizacion.resultado = False
            pedido.estado = EstadoPedido.RECHAZADO
            
        #tratamos de guardar todo junto
        try:
            db.session.add(solicitud)
            db.session.commit() # Guardamos los cambios en la base de datos
        except Exception:
            db.session.rollback()  # Rollback en caso de error
            raise

        authorization_dto = {
            "resultado": "Autorizado" if autorizacion.resultado else "Rechazado",
            "fechahora": autorizacion.fechahora.strftime("%Y-%m-%d %H:%M"),
            "nombre_usuario": f"{autorizacion.usuario.nombre} {autorizacion.usuario.apellido}",  # Aquí deberías obtener el nombre del usuario a partir del user_id
            "pedido_id": pedido.pedido_id
        }
        
        return authorization_dto

    @staticmethod
    def reject_request(request_id: int, user_id: int):
        "Rechaza completamnete un pedido"



    