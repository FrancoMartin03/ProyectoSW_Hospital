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
        consulta = (
            select(Pedido)
        )


    @staticmethod
    def get_request_detail(request_id: int):
        "Obtiene un pedido con sus solicitudes y datos de autorización"

    @staticmethod
    def authorize_request(request_id: int, user_id: int, decisions: list[dict[int | bool]]):
        """
        Recibe un listado de solicitudes nominadas indicando cuáles quedan autorizadas y cuáles no
        Cada elemento de decisions sería:
        {"solicitud_id": 1, "autorizada": True}
        """

        pedido = db.session.scalar(
            select(Pedido).where(Pedido.pedido_id == request_id, Pedido.estado == EstadoPedido.CONFIRMADO)
        )

        if pedido is None:
            raise ValueError("Pedido no encontrado o no está en estado CONFIRMADO")

    
        #Obtenemos todas las solicitudes del pedido 
        #Scalars() devuelve las instancias SolicitudComida
        #y all las reúne en una lista.
        solicitudes = db.session.scalars(
            select(SolicitudComida).where(
                SolicitudComida.pedido_id == request_id
            ).all()
        )

        #mapeamos las solicitudes por su ID para poder acceder a ellas fácilmente
        solicitudes_por_id = {
            solicitud.solicitud_id: solicitud 
            for solicitud in solicitudes
        }

        #Ya si la cantidad de solicitudes no es igual
       if solicitudes_por_id



    @staticmethod
    def reject_request(request_id: int, user_id: int):
        "Rechaza completamnete un pedido"



    