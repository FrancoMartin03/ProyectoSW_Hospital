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
        """Lista los pedidos del sector del usuario, con filtros opcionales y paginado."""

        if filters is None:
            filters = {}

        #1. Consulta por todos los pedidos.
        consulta = select(Pedido)

        #2. Filtra por sector del usuario: un Jefe solo ve los pedidos de su sector.
        #   Si sector_usuario es None (Administrador), ve los de todos los sectores.
        if sector_usuario is not None:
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
        #   El pedido no tiene comida ni menú: están en sus solicitudes, por eso se hace join.
        #   El distinct evita que un pedido aparezca repetido una vez por cada solicitud que coincide.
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
        
        #8. Cuento el total para el paginado, antes del limit, así se sabe cuántas páginas hay.
        total = db.session.scalar(select(func.count()).select_from(consulta.subquery()))

        #9. Limit y offset para el paginado.
        consulta = consulta.limit(per_page).offset((page - 1) * per_page)

        #10. Ejecuto la consulta y devuelvo los resultados.
        pedidos = db.session.scalars(consulta).all()
        
        return [PedidoListadoDTO.from_entity(p) for p in pedidos], total

    @staticmethod
    def sumar_mes(fecha, semana, dia_semana):
        """Devuelve el mismo día de la semana en la misma semana del mes siguiente (ej: 2.º martes)."""
        #1. Calculo el mes y año siguientes (diciembre pasa a enero del año que viene).
        mes = fecha.month
        year = fecha.year
        if fecha.month == 12:
            mes = 1
            year = fecha.year + 1
        else:
            mes = fecha.month + 1
        
        #2. monthrange devuelve en qué día de la semana arranca el mes y cuántos días tiene.
        primer_dia_semana, dia_del_mes = calendar.monthrange(year, mes)

        #3. Primer día del mes que cae en dia_semana, y le sumo las semanas que correspondan.
        dia = 1 + (dia_semana - primer_dia_semana) % 7 + (semana - 1) * 7

        #4. Si el mes siguiente no tiene esa 5.ª semana (ej: no hay 5.º martes), uso la última.
        if dia > dia_del_mes:
            dia -= 7

        return  date(year, mes, dia)
         
        

    @staticmethod
    def _generar_fechas(periodicidad, desde, hasta=None):
        """Genera las fechas en las que hay que crear un pedido, según la periodicidad."""
        #1. No se piden comidas para días que ya pasaron (hoy sí se puede).
        if desde < date.today():
            raise ValueError("La fecha de inicio no puede ser anterior a hoy.")
        #2. Sin fecha de fin, el pedido es de un solo día.
        if hasta is None:
            hasta = desde
        if hasta < desde:
            raise ValueError("La fecha de fin debe ser mayor que la fecha de inicio")
        if periodicidad not in [e.value for e in Periodicidad]:
            raise ValueError("Periodicidad no válida")
        
        
        fechas = []

        #3. Avanzo desde "desde" hasta "hasta" según la periodicidad:
        #   diario de a 1 día, semanal de a 7 días, mensual al mismo día de la semana del mes siguiente.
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
            # Se repite el mismo día de la semana (ej: 2.º martes) y no el mismo número de día,
            # que podría caer en fin de semana. De la fecha inicial saco esa semana y ese día.
            semana = (desde.day - 1) // 7 + 1
            dia_semana = desde.weekday()
            actual = desde
            while actual <= hasta:
                fechas.append(actual)
                actual = RequestService.sumar_mes(actual, semana, dia_semana)

        return fechas

    @staticmethod
    def _validar_detalle(detalle):
        """Valida el detalle de comidas y devuelve todos los DNIs incluidos, sin repetir."""
        comidas_vistas = set()
        todos_los_dnis = set()

        #1. Recorro cada comida del detalle y valido su formato.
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

            #2. Guardo la comida para detectar repetidas y junto los DNIs de todas las comidas.
            #   Es un set para buscar cada persona una sola vez, aunque esté en varias comidas.
            comidas_vistas.add(tipo_comida)
            todos_los_dnis.update(personas)

        return todos_los_dnis

    @staticmethod
    def _validar_personas(dnis, sector_usuario):
        """Valida que cada persona exista, esté activa y pueda incluirse en un pedido del sector."""
        personas_validadas = {}

        for dni in dnis:
            #1. Busco la persona por su DNI (es la clave primaria).
            persona = db.session.get(Persona, dni)

            if persona is None:
                raise ValueError(f"La persona con DNI {dni} no existe.")
            if not persona.activo:
                raise ValueError(f"La persona con DNI {dni} no está activa.")
            #2. Los Residentes rotan entre sectores, así que la consigna permite incluirlos en
            #   pedidos de cualquier sector. El resto tiene que ser del sector del Jefe.
            if persona.tipo.TipoPersona != "Residente" and persona.sector_id != sector_usuario:
                raise ValueError(f"La persona con DNI {dni} no pertenece al sector.")

            personas_validadas[dni] = persona

        return personas_validadas

    @staticmethod
    def _verificar_fechas_libres(sector_usuario, fechas):
        """Verifica que el sector no tenga ya un pedido en ninguna de las fechas."""
        #1. Busco pedidos del sector en cualquiera de las fechas a crear.
        consulta = select(Pedido).where(
            Pedido.sector_id == sector_usuario,
            Pedido.Fecha.in_(fechas)
        )

        pedidos_repetidos = db.session.scalars(consulta).all()

        #2. Hay un único pedido por sector y fecha: si una sola fecha está ocupada no se crea
        #   ninguna, e informo todas las repetidas juntas en el mensaje.
        if pedidos_repetidos:
            fechas_repetidas = ", ".join(str(p.Fecha) for p in pedidos_repetidos)
            raise DuplicatedRequestError(f"Ya existe un pedido para el mismo sector en las fechas: {fechas_repetidas}.")

    @staticmethod
    def _buscar_menus(detalle, personas_validadas, usuario_id):
        """Busca el menú que le corresponde a cada persona en cada comida, y lo crea si no está cargado."""
        menus = {}
        for item in detalle:
            tipo_comida = item.get('tipoComida')
            for dni in item.get('personas'):
                persona = personas_validadas[dni]
                #1. El tipo de menú no lo elige el Jefe: sale de la ficha de la persona.
                #   Un Menu es tipo de menú + comida (ej: Celíaco + Almuerzo), esa es la clave.
                clave = (persona.tipoMenu_id, tipo_comida)
                #2. Si ya busqué ese menú para otra persona, lo reuso y no vuelvo a consultar la base.
                if clave not in menus:
                    menu = db.session.scalar(select(Menu).where(
                        Menu.tipoMenu_id == clave[0], Menu.tipoComida == clave[1]))
                    #3. Si el tipo de menú y la comida existen en el sistema, el menú existe:
                    #   si todavía no está en la tabla lo agrego, y se guarda junto con el pedido.
                    if menu is None:
                        menu = Menu(tipoMenu_id=clave[0], tipoComida=clave[1], usuario_id=usuario_id)
                        db.session.add(menu)
                    menus[clave] = menu
        return menus

    @staticmethod
    def _calcular_condiciones(detalle, sector_usuario):
        """Calcula si cada persona queda Regular o Excepción, según el cupo del sector."""
        condiciones = {}

        for item in detalle:
            tipo_comida = item.get('tipoComida')
            personas = item.get('personas')

            #1. Busco el cupo del sector para esa comida.
            cuota = db.session.scalar(select(Cuota).where(
                Cuota.sector_id == sector_usuario,
                Cuota.tipoComida == tipo_comida
            ))
            #2. Si el sector no tiene cupo cargado para esa comida, el cupo es 0:
            #   todas las personas quedan como Excepción.
            cupo = cuota.cupo_maximo if cuota else 0

            #3. enumerate da la posición de cada persona (0, 1, 2...): las primeras hasta llenar
            #   el cupo son Regular y el resto Excepción. El tipo de menú no cuenta para el cupo.
            for posicion, dni in enumerate(personas):
                if posicion < cupo:
                    condiciones[(tipo_comida, dni)] = CondicionSolicitud.REGULAR
                else:
                    condiciones[(tipo_comida, dni)] = CondicionSolicitud.EXCEPCION

        return condiciones
    

    @staticmethod
    def create_request(data, sector_usuario, usuario_id):
        """Crea un pedido por cada fecha de la periodicidad, todos con el mismo detalle."""

        #1. Leo los datos del request y valido que estén los obligatorios.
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

        #2. Las fechas llegan como texto "AAAA-MM-DD": las paso a date.
        desde = date.fromisoformat(desde)
        if hasta:
            hasta = date.fromisoformat(hasta)

        #3. Hago TODAS las validaciones antes de escribir en la base: si algo falla,
        #   no queda ningún pedido creado a medias.
        todos_los_dnis = RequestService._validar_detalle(detalle)
        fechas = RequestService._generar_fechas(periodicidad, desde, hasta)
        personas_validadas = RequestService._validar_personas(todos_los_dnis, sector_usuario)
        RequestService._verificar_fechas_libres(sector_usuario, fechas)
        condiciones = RequestService._calcular_condiciones(detalle, sector_usuario)

        pedidos_creados = []
        try:
            menus = RequestService._buscar_menus(detalle, personas_validadas, usuario_id)
            #4. Un pedido por fecha, y adentro una solicitud por cada persona de cada comida.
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
                            menu = menus[(persona.tipoMenu_id, tipo_comida)],
                            tipoMenu_id = persona.tipoMenu_id,
                            condicion = condiciones[(tipo_comida, dni)]
                        )
                        db.session.add(solicitud)

            #5. Un solo commit para todos los pedidos: se guardan todos o ninguno.
            db.session.commit()
        except Exception:
            #6. Si algo falla al guardar, rollback: no queda ningún pedido a medias.
            db.session.rollback()
            raise 
        
        return [PedidoDTO.from_entity(p) for p in pedidos_creados]


    @staticmethod
    def get_request_by_id(request_id, sector_usuario):
        """Devuelve el detalle de un pedido del sector del usuario, o None si no existe."""
        #1. Busco el pedido. Si no existe devuelvo None: el service no sabe de HTTP.
        pedido = db.session.get(Pedido, request_id)
        
        if pedido is None:
            return None

        #2. Un Jefe solo puede ver pedidos de su sector (403).
        if sector_usuario is not None and sector_usuario != pedido.sector_id:
            raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")
            

        return PedidoDetalleDTO.from_entity(pedido) 
        


    @staticmethod
    def update_request(request_id, data, sector_usuario ):
        """Reemplaza las personas de un pedido confirmado del sector del usuario."""
        #1. Busco el pedido. Si no existe devuelvo None (404 en el controller).
        pedido = db.session.get(Pedido, request_id)

        if pedido is None:
            return None

        #2. Solo el sector dueño puede editarlo (403).
        if sector_usuario is not None and sector_usuario != pedido.sector_id:
            raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")

        #3. Solo se edita si está CONFIRMADO: autorizado o rechazado ya no se toca (409).
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise AlreadyAuthorizedError("El pedido ya fue autorizado o rechazado")
        #   Tampoco se edita un pedido de un día que ya pasó (hoy sí se puede).
        if pedido.Fecha < date.today():
            raise ValueError("No se puede modificar un pedido de un día que ya pasó.")

        # Solo se edita el detalle: cada pedido es de un sector y una fecha,
        # y la periodicidad solo sirve al crear (no se guarda en el pedido).
        detalle = data.get('detalle')

        if not detalle:
            raise ValueError("El detalle de comida es requerido.")

        #4. Valido todo ANTES de tocar la base, así si algo falla no hay nada que deshacer.
        todos_los_dnis = RequestService._validar_detalle(detalle)
        personas_validadas = RequestService._validar_personas(todos_los_dnis, pedido.sector_id)
        #5. Recalculo Regular/Excepción con el cupo actual del sector (lo pide la consigna al modificar).
        condiciones = RequestService._calcular_condiciones(detalle, pedido.sector_id)

        try:
            menus = RequestService._buscar_menus(detalle, personas_validadas, pedido.usuario_id)
            # Borro las solicitudes viejas. El flush manda los DELETE a la base antes que los
            #   INSERT de las nuevas; si no, la misma persona chocaría con el UniqueConstraint.
            for solicitud in pedido.solicitudes:
                db.session.delete(solicitud)

            db.session.flush()

            # Creo las solicitudes nuevas con el menú y la condición ya calculados.
            for item in detalle:
                tipo_comida = item.get('tipoComida')
                for dni in item.get('personas'):
                    persona = personas_validadas[dni]
                    solicitud = SolicitudComida(
                        pedido = pedido,
                        persona_dni = dni,
                        menu = menus[(persona.tipoMenu_id, tipo_comida)],
                        tipoMenu_id = persona.tipoMenu_id,
                        condicion = condiciones[(tipo_comida, dni)]
                    )
                    db.session.add(solicitud)

            # Actualizo la fecha de modificación y guardo todo junto.
            pedido.ultimaModificacion = func.now()
            db.session.commit()
        except Exception:
            # Si algo falla, rollback
            db.session.rollback()
            raise 

        return PedidoDTO.from_entity(pedido)
        
        
        

       


    @staticmethod
    def delete_request(request_id, sector_usuario):
        """Elimina un pedido confirmado del sector del usuario, junto con sus solicitudes."""
        #1. Busco el pedido. Si no existe devuelvo None (404 en el controller).
        pedido = db.session.get(Pedido, request_id)

        if pedido is None:
            return None

        #2. Solo el sector dueño puede eliminarlo (403).
        if sector_usuario is not None and sector_usuario != pedido.sector_id:
            raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")

        #3. Solo se elimina si está CONFIRMADO: los revisados por Alimentación se conservan (409).
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise AlreadyAuthorizedError("El pedido ya fue autorizado o rechazado")

        try:
            #4. Primero las solicitudes y después el pedido: las solicitudes apuntan al pedido
            #   con una clave foránea, así que no puede quedar ninguna "huérfana".
            for solicitud in pedido.solicitudes:
                db.session.delete(solicitud)

            db.session.delete(pedido)
            db.session.commit()
        except Exception:
            #5. Si algo falla, rollback: no queda el pedido sin sus solicitudes.
            db.session.rollback()
            raise 
        
        return True
