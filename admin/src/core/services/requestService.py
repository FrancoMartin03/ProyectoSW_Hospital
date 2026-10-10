from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.modelos.personas.persona import Persona
from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from src.core.DTOs.pedido_dto import PedidoDTO, PedidoDetalleDTO, PedidoListadoDTO
from src.core.modelos.pedidos.pedido import EstadoPedido
from src.core.exceptions import AlreadyAuthorizedError, ForbiddenSectorError, DuplicatedRequestError
from src.core.enums.tipoComida_enum import TipoComida as TipoComidaEnum
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from src.core.enums.periodicidad_enum import Periodicidad
from src.core.modelos.cuotas.cuota import Cuota
from src.core.enums.solicitud_enum import CondicionSolicitud



from datetime import date, timedelta

import calendar

from sqlalchemy import select, true
from sqlalchemy.sql import func

class RequestService:


    @staticmethod
    def get_paginated_requests(sector_usuario, page=1, per_page=25, filters=None):
        """Devuelve lista de pedidos."""

        if filters is None:
            filters = {}

        #1. Consulta por todos los pedidos.
        consulta = select(Pedido)

        #2. Filtra por sector del usuario
        consulta = consulta.where(Pedido.sector_id == sector_usuario)

        #3. Filtra por fecha de inicio y fin si es que hay filtro.
        fechainicio = filters.get('fechainicio')
        fechafin = filters.get('fechafin')
        if fechainicio:
            fechainicio = date.fromisoformat(fechainicio)
            consulta = consulta.where(Pedido.Fecha >= fechainicio)
        if fechafin:
            fechafin = date.fromisoformat(fechafin)
            consulta = consulta.where(Pedido.Fecha <= fechafin)

        #4 y 5. Filtra por tipo de comida y menu si es que hay.
        tipo_comida = filters.get('tipo_comida')
        tipo_menu = filters.get('tipo_menu')
        if tipo_comida or tipo_menu: 
            consulta = (
                consulta
                .join(SolicitudComida, SolicitudComida.pedido_id == Pedido.pedido_id)
                .join(Menu, Menu.menu_id == SolicitudComida.menu_id)
                .join(TipoMenu, TipoMenu.tipo_menu_id == SolicitudComida.tipoMenu_id).distinct()
            )
            if tipo_comida:
                if tipo_comida not in [e.value for e in TipoComidaEnum]:
                    raise ValueError("Tipo de comida no válido")
                consulta = consulta.where(Menu.tipoComida == tipo_comida)
            if tipo_menu:
                if tipo_menu not in [e.value for e in TipoMenuEnum]:
                    raise ValueError("Tipo de menu no válido")
                consulta = consulta.where(TipoMenu.tipo== tipo_menu)

        #6. Filtra por estado si es que hay.
        estado = filters.get('estado')
        if estado:
            if estado not in [e.value for e in EstadoPedido]:
                raise ValueError("Estado no válido")
            consulta = consulta.where(Pedido.estado == estado)

        #7. Ordeno por fecha de creación descendente.
        consulta = consulta.order_by(Pedido.fechaCreacion.desc())
        
        #8. Cuento el total para el paginado. 
        total = db.session.scalar(select(func.count()).select_from(consulta.subquery()))

        #9. Limit y offset para el paginado.
        consulta = consulta.limit(per_page).offset((page - 1) * per_page)

        #10. Ejecuto la consulta y devuelvo los resultados.
        pedidos = db.session.scalars(consulta).all()
        
        return [PedidoListadoDTO.from_entity(p) for p in pedidos], total

    @staticmethod
    def sumar_mes(fecha, semana, dia_semana):
        """Devuelve la fecha del mismo día de la semana, en la misma semana del mes siguiente."""
        mes = fecha.month
        year = fecha.year
        if fecha.month == 12:
            mes = 1
            year = fecha.year + 1
        else:
            mes = fecha.month + 1
        
        primer_dia_semana, dia_del_mes = calendar.monthrange(year, mes)
        dia = 1 + (dia_semana - primer_dia_semana) % 7 + (semana - 1) * 7
        if dia > dia_del_mes:
            dia -= 7

        return  date(year, mes, dia)
         
        

    @staticmethod
    def _generar_fechas(periodicidad, desde, hasta=None):
        """Genera las fechas de un pedido según la preiodicidad"""
        
        if hasta is None:
            hasta = desde
        if hasta < desde:
            raise ValueError("La fecha de fin debe ser mayor que la fecha de inicio")
        if periodicidad not in [e.value for e in Periodicidad]:
            raise ValueError("Periodicidad no válida")
        
        
        fechas = []

        if periodicidad == Periodicidad.DIARIO:
            actual = desde
            while actual <= hasta:
                fechas.append(actual)
                actual += timedelta(days=1)
        elif periodicidad == Periodicidad.SEMANAL:
            actual = desde
            while actual <= hasta:
                fechas.append(actual)
                actual += timedelta(weeks=1)
        elif periodicidad == Periodicidad.MENSUAL:
            semana = (desde.day - 1) // 7 + 1
            dia_semana = desde.weekday()
            actual = desde
            while actual <= hasta:
                fechas.append(actual)
                actual = RequestService.sumar_mes(actual, semana, dia_semana)

        return fechas

    @staticmethod
    def _validar_detalle(detalle):
        """Valida el detalle por comida y devuelve el conjunto de todos los DNIs incluidos."""
        comidas_vistas = set()
        todos_los_dnis = set()

        for item in detalle:
            tipo_comida = item.get('tipoComida')
            personas = item.get('personas')

            if tipo_comida not in [e.value for e in TipoComidaEnum]:
                raise ValueError("Tipo de comida no válido.")
            if tipo_comida in comidas_vistas:
                raise ValueError("Tipo de comida repetido.")
            if personas is None or len(personas) <= 0:
                raise ValueError("El número de personas es requerido y debe ser mayor a 0.")
            if len(set(personas)) != len(personas):
                raise ValueError("Hay DNIS repetidos en la misma comida.")

            comidas_vistas.add(tipo_comida)
            todos_los_dnis.update(personas)

        return todos_los_dnis

    @staticmethod
    def _validar_personas(dnis, sector_usuario):
        """Valida que cada persona exista, esté activa y pueda incluirse en un pedido del sector.

        Devuelve un diccionario {dni: persona}.
        """
        personas_validadas = {}

        for dni in dnis:
            persona = db.session.get(Persona, dni)

            if persona is None:
                raise ValueError(f"La persona con DNI {dni} no existe.")
            if not persona.activo:
                raise ValueError(f"La persona con DNI {dni} no está activa.")
            if persona.tipo.TipoPersona != "Residente" and persona.sector_id != sector_usuario:
                raise ValueError(f"La persona con DNI {dni} no pertenece al sector.")

            personas_validadas[dni] = persona

        return personas_validadas

    @staticmethod
    def _verificar_fechas_libres(sector_usuario, fechas):
        """Lanza DuplicatedRequestError si el sector ya tiene un pedido en alguna de las fechas."""
        consulta = select(Pedido).where(
            Pedido.sector_id == sector_usuario,
            Pedido.Fecha.in_(fechas)
        )

        pedidos_repetidos = db.session.scalars(consulta).all()

        if pedidos_repetidos:
            fechas_repetidas = ", ".join(str(p.Fecha) for p in pedidos_repetidos)
            raise DuplicatedRequestError(f"Ya existe un pedido para el mismo sector en las fechas: {fechas_repetidas}.")

    @staticmethod
    def _buscar_menus(detalle, personas_validadas):
        """Busca los menus para cada comida y persona."""
        menus = {}
        for item in detalle:
            tipo_comida = item.get('tipoComida')
            for dni in item.get('personas'):
                persona = personas_validadas[dni]
                clave = (persona.tipoMenu_id, tipo_comida)
                if clave not in menus:
                    menu = db.session.scalar(select(Menu).where(
                        Menu.tipoMenu_id == clave[0], Menu.tipoComida == clave[1]))
                    if menu is None:
                        raise ValueError(f"No existe un menu para el tipo de comida {tipo_comida} y tipo de menu {clave[0]}.")
                    menus[clave] = menu
        return menus

    @staticmethod
    def _calcular_condiciones(detalle, sector_usuario):
        """Devuelve la condición (Regular o Excepción) de cada persona en cada comida según el cupo del sector."""
        condiciones = {}

        for item in detalle:
            tipo_comida = item.get('tipoComida')
            personas = item.get('personas')

            cuota = db.session.scalar(select(Cuota).where(
                Cuota.sector_id == sector_usuario,
                Cuota.tipoComida == tipo_comida
            ))
            cupo = cuota.cupo_maximo if cuota else 0

            for posicion, dni in enumerate(personas):
                if posicion < cupo:
                    condiciones[(tipo_comida, dni)] = CondicionSolicitud.REGULAR
                else:
                    condiciones[(tipo_comida, dni)] = CondicionSolicitud.EXCEPCION

        return condiciones
    

    @staticmethod
    def create_request(data, sector_usuario, usuario_id):
        """Crea los pedidos de un sector según la periodicidad indicada."""

        periodicidad = data.get('periodicidad')
        desde = data.get('desde')
        hasta = data.get('hasta')
        detalle = data.get('detalle')

        if periodicidad not in [e.value for e in Periodicidad] or periodicidad is None:
            raise ValueError("Periodicidad no válida.")
        if desde is None:
            raise ValueError("La fecha de inicio es requerida.")
        if not detalle:
            raise ValueError("El detalle de comida es requerido.")

        desde = date.fromisoformat(desde)
        if hasta:
            hasta = date.fromisoformat(hasta)

        todos_los_dnis = RequestService._validar_detalle(detalle)
        fechas = RequestService._generar_fechas(periodicidad, desde, hasta)
        personas_validadas = RequestService._validar_personas(todos_los_dnis, sector_usuario)
        RequestService._verificar_fechas_libres(sector_usuario, fechas)
        menus = RequestService._buscar_menus(detalle, personas_validadas)
        condiciones = RequestService._calcular_condiciones(detalle, sector_usuario)

        pedidos_creados = []

        for fecha in fechas:
            pedido = Pedido(Fecha=fecha, usuario_id=usuario_id, sector_id=sector_usuario)
            db.session.add(pedido)
            pedidos_creados.append(pedido)

            for item in detalle:
                tipo_comida = item.get('tipoComida')
                for dni in item.get('personas'):
                    persona = personas_validadas[dni]
                    solicitud = SolicitudComida(
                        pedido = pedido,
                        persona_dni = dni,
                        menu_id = menus[(persona.tipoMenu_id, tipo_comida)].menu_id,
                        tipoMenu_id = persona.tipoMenu_id,
                        condicion = condiciones[(tipo_comida, dni)]
                    )
                    db.session.add(solicitud)

        db.session.commit()
        return [PedidoDTO.from_entity(p) for p in pedidos_creados]
        


    @staticmethod
    def get_request_by_id(request_id, sector_usuario):
        """Devuelve un pedido por su id, o None si no existe."""
        pedido = db.session.get(Pedido, request_id)
        
        if pedido is None:
            return None
       
        if sector_usuario != pedido.sector_id:
            raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")
            

        return PedidoDetalleDTO.from_entity(pedido) 
        


    @staticmethod
    def update_request(request_id, data, sector_usuario ):
        """Actualiza un pedido existente."""
        
        pedido = db.session.get(Pedido, request_id)

        if pedido is None:
            return None
        
        if sector_usuario != pedido.sector_id:
            raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")
        
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise AlreadyAuthorizedError("El pedido ya fue autorizado o rechazado")

        detalle = data.get('detalle')

        if not detalle:
            raise ValueError("El detalle de comida es requerido.")

        todos_los_dnis = RequestService._validar_detalle(detalle)
        personas_validadas = RequestService._validar_personas(todos_los_dnis, sector_usuario)
        menus = RequestService._buscar_menus(detalle, personas_validadas)
        condiciones = RequestService._calcular_condiciones(detalle, sector_usuario)

        for solicitud in pedido.solicitudes:
            db.session.delete(solicitud)
        
        db.session.flush()

        for item in detalle:
            tipo_comida = item.get('tipoComida')
            for dni in item.get('personas'):
                persona = personas_validadas[dni]
                solicitud = SolicitudComida(
                    pedido = pedido,
                    persona_dni = dni,
                    menu_id = menus[(persona.tipoMenu_id, tipo_comida)].menu_id,
                    tipoMenu_id = persona.tipoMenu_id,
                    condicion = condiciones[(tipo_comida, dni)]
                )
                db.session.add(solicitud)

        pedido.ultimaModificacion = func.now()
        db.session.commit()

        return PedidoDTO.from_entity(pedido)
        
        
        

       


    @staticmethod
    def delete_request(request_id, sector_usuario):
        """Elimina un pedido existente."""   
        pedido = db.session.get(Pedido, request_id)
        
        if pedido is None:
            return None
        
        if sector_usuario != pedido.sector_id:
            raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")
        
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise AlreadyAuthorizedError("El pedido ya fue autorizado o rechazado")
        
        for solicitud in pedido.solicitudes:
            db.session.delete(solicitud)

        db.session.delete(pedido)
        db.session.commit()
        
        return True