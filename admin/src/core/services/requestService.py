from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.modelos.personas.persona import Persona
from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from src.core.DTOs.pedido_dto import PedidoDTO, PedidoDetalleDTO, PedidoListadoDTO
from src.core.modelos.pedidos.pedido import EstadoPedido
from src.core.excepciones.excepciones import ForbiddenError, ConflictError, ValidationError, NotFoundError
from src.core.validators.requestValidator import (
    validar_crear_pedido, validar_actualizar_pedido, validar_filtros_pedidos,
)
from src.core.enums.periodicidad_enum import Periodicidad
from src.core.modelos.cuotas.cuota import Cuota
from src.core.enums.solicitud_enum import CondicionSolicitud
from src.core.services.mealAssignmentService import MealAssignmentService
from src.core.enums.tipoComida_enum import TipoComida
from datetime import date, datetime, timedelta
from src.core.utils.time import today_local, now_local
from src.core.services.generalSettingsService import generalSettingsService
from calendar import monthrange

from sqlalchemy import select
from sqlalchemy.sql import func
from sqlalchemy.exc import IntegrityError

class RequestService:


    @staticmethod
    def get_paginated_requests(sector_usuario, page=1, per_page=25, filters=None):
        """Lista los pedidos del sector del usuario, con filtros opcionales y paginado."""

        filters, errores = validar_filtros_pedidos({} if filters is None else filters)
        if errores:
            raise ValidationError("Filtros inválidos.", campos=errores)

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
                consulta = consulta.where(Menu.tipoComida == tipo_comida)
            if tipo_menu:
                consulta = consulta.where(TipoMenu.tipo== tipo_menu)

        #6. Filtra por estado si es que hay.
        estado = filters.get('estado')
        if estado:
            consulta = consulta.where(Pedido.estado == estado)

        #7. Ordeno por fecha de creación descendente.
        consulta = consulta.order_by(
            Pedido.fechaCreacion.desc(),
            Pedido.pedido_id.desc(),
        )
        
        #8. Cuento el total para el paginado, antes del limit, así se sabe cuántas páginas hay.
        total = db.session.scalar(select(func.count()).select_from(consulta.subquery()))

        #9. Limit y offset para el paginado.
        consulta = consulta.limit(per_page).offset((page - 1) * per_page)

        #10. Ejecuto la consulta y devuelvo los resultados.
        pedidos = db.session.scalars(consulta).all()
        
        return [PedidoListadoDTO.from_entity(p) for p in pedidos], total

    @staticmethod
    def _generar_fechas(periodicidad, desde, hasta=None, excluir_fechas=None):
        """Genera cada día del rango excepto los excluidos, con datos ya validados."""
        if periodicidad not in {p.value for p in Periodicidad}:
            raise ValidationError("Periodicidad no válida")

        # Cada periodicidad representa un período completo y genera un pedido por día.
        if periodicidad == Periodicidad.DIARIO.value:
            fin_esperado = desde
        elif periodicidad == Periodicidad.SEMANAL.value:
            fin_esperado = desde + timedelta(days=6)
        else:
            mes_siguiente = 1 if desde.month == 12 else desde.month + 1
            anio_siguiente = desde.year + 1 if desde.month == 12 else desde.year
            dia_siguiente = min(
                desde.day,
                monthrange(anio_siguiente, mes_siguiente)[1],
            )
            fin_esperado = date(
                anio_siguiente,
                mes_siguiente,
                dia_siguiente,
            ) - timedelta(days=1)

        if hasta is not None and hasta != fin_esperado:
            raise ValidationError(
                "Las fechas no coinciden con la periodicidad seleccionada."
            )

        hasta = fin_esperado

        # Las exclusiones llegan como textos ISO normalizados por el validator.
        excluidas = {date.fromisoformat(fecha) for fecha in (excluir_fechas or [])}
        cantidad_dias = (hasta - desde).days + 1
        fechas = [
            desde + timedelta(days=posicion)
            for posicion in range(cantidad_dias)
            if desde + timedelta(days=posicion) not in excluidas
        ]
        if not fechas:
            raise ValidationError(
                "Debe quedar al menos un día seleccionado.",
                campos={"excluir_fechas": "Debe quedar al menos un día seleccionado."},
            )

        # Solo se comprueban los días seleccionados, usando la fecha de Argentina.
        hoy = today_local()
        pasadas = [fecha.isoformat() for fecha in fechas if fecha < hoy]
        if pasadas:
            raise ValidationError(
                "No se pueden crear pedidos para fechas pasadas.",
                campos={"desde": "La selección incluye fechas pasadas."},
                detalle={"fechas": pasadas},
            )
        return fechas

    @staticmethod
    def _validar_horario_corte(fechas, horario_corte):
        ahora = now_local()
        fechas_vencidas = []

        for fecha in fechas:
            # El límite corresponde al día anterior al pedido.
            limite = datetime.combine(
                fecha - timedelta(days=1),
                horario_corte,
                tzinfo=ahora.tzinfo,
            )

            if ahora > limite:
                fechas_vencidas.append(fecha.isoformat())

        if fechas_vencidas:
            raise ValidationError(
                "El horario de corte ya pasó para las fechas indicadas.",
                detalle={"fechas": fechas_vencidas},
            )
    @staticmethod
    def _validar_sector_activo(sector_id):
        """Comprueba que el sector exista y pueda recibir pedidos nuevos."""
        sector = db.session.get(Sector, sector_id)
        if sector is None:
            raise NotFoundError("Sector no encontrado.")
        if not sector.activo:
            raise ValidationError(
                "No se pueden crear pedidos para un sector inactivo.",
                campos={"sector_id": "El sector debe estar activo."},
            )
    @staticmethod
    def _verificar_residentes_asignados(detalle, personas_validadas, fechas, sector_id):
        """Verifica que los residentes en el pedido no tengan la misma comida en la misma fecha asignada a otro sector."""
        for item in detalle:
            tipo_comida = item.get('tipoComida')
            for dni in item.get('personas'):
                persona = personas_validadas[dni]
                if persona.tipo.TipoPersona == "Residente":
                    for fecha in fechas:
                        asignacion = MealAssignmentService.find_assigned_meal(
                            dni, fecha, TipoComida(tipo_comida), excluir_sector_id=sector_id
                        )
                        if asignacion:
                            raise ConflictError(
                                f"{persona.nombreCompleto} (DNI {dni}) ya tiene "
                                f"{tipo_comida} el {fecha.isoformat()} "
                                f"en el sector {asignacion['sector']}."
                            )

    @staticmethod
    def _validar_personas(dnis, sector_usuario):
        """Valida que cada persona exista, esté activa y pueda incluirse en un pedido del sector."""
        personas_validadas = {}

        for dni in dnis:
            #1. Busco la persona por su DNI (es la clave primaria).
            persona = db.session.get(Persona, dni)

            if persona is None:
                raise ValidationError(f"La persona con DNI {dni} no existe.")
            if not persona.activo:
                raise ValidationError(f"La persona con DNI {dni} no está activa.")
            #2. Los Residentes rotan entre sectores, así que la consigna permite incluirlos en
            #   pedidos de cualquier sector. El resto tiene que ser del sector del Jefe.
            if persona.tipo.TipoPersona != "Residente" and persona.sector_id != sector_usuario:
                raise ValidationError(f"La persona con DNI {dni} no pertenece al sector.")

            personas_validadas[dni] = persona

        return personas_validadas

    @staticmethod
    def validate_person_for_request(dni, sector_usuario):
        """Valida y devuelve una persona antes de incorporarla al formulario privado."""
        dni = str(dni).strip()
        return RequestService._validar_personas([dni], sector_usuario)[dni]

    @staticmethod
    def _verificar_fechas_libres(sector_usuario, fechas):
        """Rechaza la carga si algún día seleccionado ya tiene pedido en el sector."""
        consulta = (
            select(Pedido)
            .where(Pedido.sector_id == sector_usuario, Pedido.Fecha.in_(fechas))
            .order_by(Pedido.Fecha, Pedido.pedido_id)
        )
        pedidos_repetidos = db.session.scalars(consulta).all()
        if pedidos_repetidos:
            # El calendario recibe la fecha y el ID necesario para abrir cada pedido.
            conflictos = [
                {"fecha": pedido.Fecha.isoformat(), "request_id": pedido.pedido_id}
                for pedido in pedidos_repetidos
            ]
            raise ConflictError(
                "Ya existe un pedido para el sector en alguna fecha seleccionada.",
                detalle={"fechas": conflictos},
            )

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
        """Crea un pedido por día seleccionado, sin registrar una carga parcial."""

        data, errores = validar_crear_pedido(data)
        if errores:
            raise ValidationError("Datos inválidos.", campos=errores)

        #1. Leo los datos que ya normalizó y validó el validator.
        periodicidad = data.get('periodicidad')
        desde = data.get('desde')
        hasta = data.get('hasta')
        detalle = data.get('detalle')


        #2. Las fechas llegan como texto "AAAA-MM-DD": las paso a date.
        desde = date.fromisoformat(desde)
        if hasta:
            hasta = date.fromisoformat(hasta)

        #3. Hago TODAS las validaciones antes de escribir en la base: si algo falla,
        #   no queda ningún pedido creado a medias.
        todos_los_dnis = {dni for item in detalle for dni in item["personas"]}
        fechas = RequestService._generar_fechas(
            periodicidad, desde, hasta, data["excluir_fechas"]
        )
        horario_corte = generalSettingsService.get_system_configuration().horario_corte
        RequestService._validar_horario_corte(fechas, horario_corte)
        RequestService._validar_sector_activo(sector_usuario)
        personas_validadas = RequestService._validar_personas(todos_los_dnis, sector_usuario)
        RequestService._verificar_fechas_libres(sector_usuario, fechas)
        condiciones = RequestService._calcular_condiciones(detalle, sector_usuario)
        RequestService._verificar_residentes_asignados(detalle, personas_validadas, fechas, sector_usuario)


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
        except IntegrityError as error:
            # Si otro usuario ocupó una fecha tras la consulta, se deshace toda la carga.
            db.session.rollback()
            origen = error.orig
            tabla = getattr(getattr(origen, "diag", None), "table_name", None)
            if getattr(origen, "sqlstate", None) == "23505" and tabla == "pedido":
                # Después del rollback ya se puede consultar el pedido que ganó la carrera.
                RequestService._verificar_fechas_libres(sector_usuario, fechas)
            # No se ocultan otras restricciones de integridad como si fueran duplicados.
            raise
        except Exception:
            #6. Si algo falla al guardar, rollback: no queda ningún pedido a medias.
            db.session.rollback()
            raise 
        
        return [PedidoDTO.from_entity(p) for p in pedidos_creados]


    @staticmethod
    def get_request_by_id(request_id, sector_usuario):
        """Devuelve el detalle o lanza NotFoundError/ForbiddenError."""
        #1. Busco el pedido; si no existe informo el error de dominio.
        pedido = db.session.get(Pedido, request_id)
        
        if pedido is None:
            raise NotFoundError("Pedido no encontrado.")

        #2. Un Jefe solo puede ver pedidos de su sector (403).
        if sector_usuario is not None and sector_usuario != pedido.sector_id:
            raise ForbiddenError("No tiene permisos para acceder a este pedido")
            

        return PedidoDetalleDTO.from_entity(pedido) 
        


    @staticmethod
    def _lock_request(request_id):
        """Busca y bloquea el pedido hasta el commit o rollback de la operación."""
        pedido = db.session.scalar(
            select(Pedido)
            .where(Pedido.pedido_id == request_id)
            .with_for_update()
        )
        if pedido is None:
            raise NotFoundError("Pedido no encontrado.")
        return pedido

    @staticmethod
    def _armar_preview(detalle, sector_usuario):
        """Arma las condiciones de un detalle validado sin guardar información."""
        # Reúne los DNIs sin repetir para validarlos con una sola búsqueda por persona.
        todos_los_dnis = {
            dni for item in detalle
            for dni in item["personas"]
        }

        # Comprueba que el sector exista y esté habilitado para cargar pedidos.
        RequestService._validar_sector_activo(sector_usuario)

        # Comprueba que las personas existan, estén activas y pertenezcan al sector,
        # salvo los residentes, que pueden incorporarse desde cualquier sector.
        personas_validadas = RequestService._validar_personas(
            todos_los_dnis, sector_usuario
        )

        # Usa los cupos vigentes para determinar quién queda Regular o Excepción.
        condiciones = RequestService._calcular_condiciones(detalle, sector_usuario)

        # Prepara una respuesta serializable, sin crear objetos ni hacer commit.
        solicitudes = []

        # Conserva el orden de las comidas y de las personas enviado por el cliente.
        for item in detalle:
            tipo_comida = item["tipoComida"]

            for dni in item["personas"]:
                persona = personas_validadas[dni]

                # Devuelve los datos necesarios para que Vue muestre el resumen oficial.
                solicitudes.append({
                    "dni": dni,
                    "nombre": persona.nombreCompleto,
                    "tipoComida": tipo_comida,
                    "tipoMenu": persona.tipoMenu.tipo.value,
                    "condicion": condiciones[(tipo_comida, dni)].value
                })

        # No se guarda nada: la respuesta contiene únicamente la previsualización.
        return {"solicitudes": solicitudes}

    @staticmethod
    def preview_request(data, sector_usuario):
        """Calcula las condiciones de un pedido nuevo sin guardar información."""

        # La creación incluye fechas, periodicidad, exclusiones y detalle.
        data, errores = validar_crear_pedido(data)
        if errores:
            raise ValidationError("Datos inválidos.", campos=errores)

        return RequestService._armar_preview(data["detalle"], sector_usuario)

    @staticmethod
    def preview_request_update(request_id, data, sector_usuario):
        """Calcula las condiciones de una edición sin modificar el pedido."""
        pedido = db.session.get(Pedido, request_id)

        if pedido is None:
            raise NotFoundError("Pedido no encontrado.")

        if sector_usuario is not None and sector_usuario != pedido.sector_id:
            raise ForbiddenError("No tiene permisos para acceder a este pedido")

        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise ConflictError("El pedido ya fue autorizado o rechazado")

        # En una edición solo cambia el detalle; no se deben exigir nuevamente
        # las fechas ni la periodicidad que pertenecen al alta del pedido.
        data, errores = validar_actualizar_pedido(data)
        if errores:
            raise ValidationError("Datos inválidos.", campos=errores)

        return RequestService._armar_preview(data["detalle"], pedido.sector_id)

    @staticmethod
    def update_request(request_id, data, sector_usuario ):
        """Reemplaza las personas de un pedido confirmado del sector del usuario."""
        try:
            horario_corte = generalSettingsService.get_system_configuration().horario_corte
            # Busca y bloquea el pedido antes de comprobar su estado.
            pedido = RequestService._lock_request(request_id)

            #2. Solo el sector dueño puede editarlo (403).
            if sector_usuario is not None and sector_usuario != pedido.sector_id:
                raise ForbiddenError("No tiene permisos para acceder a este pedido")

            #3. Solo se edita si está CONFIRMADO: autorizado o rechazado ya no se toca (409).
            if pedido.estado != EstadoPedido.CONFIRMADO:
                raise ConflictError("El pedido ya fue autorizado o rechazado")
            RequestService._validar_horario_corte([pedido.Fecha], horario_corte)

            data, errores = validar_actualizar_pedido(data)
            if errores:
                raise ValidationError("Datos inválidos.", campos=errores)

            # Solo se edita el detalle: cada pedido es de un sector y una fecha,
            # y la periodicidad solo sirve al crear (no se guarda en el pedido).
            detalle = data.get('detalle')

            # Valido el detalle antes de modificar las solicitudes.
            todos_los_dnis = {dni for item in detalle for dni in item["personas"]}
            personas_validadas = RequestService._validar_personas(todos_los_dnis, pedido.sector_id)
            RequestService._verificar_residentes_asignados(detalle, personas_validadas, [pedido.Fecha], pedido.sector_id)

            menus = RequestService._buscar_menus(detalle, personas_validadas, pedido.usuario_id)

            claves_recibidas = set()
            personas_ordenadas = {}

            for item in detalle:
                comida = item["tipoComida"]
                personas_ordenadas[comida] = []

                for dni in item["personas"]:
                    claves_recibidas.add((comida,dni))
            #Buscamos las soliticudes existenes para luego comparar.
            solicitudes_existentes = {}

            for solicitud in sorted(pedido.solicitudes, key=lambda s: s.solicitud_id):
                comida = solicitud.menu.tipoComida.value
                dni = solicitud.persona_dni
                clave = (comida, dni)

                solicitudes_existentes[clave] = solicitud

                if clave in claves_recibidas:
                    # Sigue en el pedido: conservamos su lugar.
                    personas_ordenadas[comida].append(dni)
                else:
                    #Ya no está en lo recibido:
                    db.session.delete(solicitud)

            for item in detalle:
                comida = item["tipoComida"]

                #Agrega las personas nuevas al final.
                for dni in item ["personas"]:
                    if (comida, dni) not in solicitudes_existentes:
                        # Si la solicitud no existía, la agrego a la lista de esa comida.
                        personas_ordenadas[comida].append(dni)

                item["personas"] = personas_ordenadas[comida]

            condiciones = RequestService._calcular_condiciones(detalle, pedido.sector_id)
            # Creo las solicitudes nuevas con el menú y la condición ya calculados.
            for item in detalle:
                tipo_comida = item.get('tipoComida')

                for dni in item.get('personas'):
                    clave = (tipo_comida, dni)
                    if clave in solicitudes_existentes:
                        # Si la solicitud ya existía, no la creo de nuevo.
                        solicitudes_existentes[clave].condicion = condiciones[clave]
                        continue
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
        try:
            horario_corte = generalSettingsService.get_system_configuration().horario_corte

            # Busca y bloquea el pedido antes de comprobar su estado.
            pedido = RequestService._lock_request(request_id)

            #2. Solo el sector dueño puede eliminarlo (403).
            if sector_usuario is not None and sector_usuario != pedido.sector_id:
                raise ForbiddenError("No tiene permisos para acceder a este pedido")

            #3. Solo se elimina si está CONFIRMADO: los revisados por Alimentación se conservan (409).
            if pedido.estado != EstadoPedido.CONFIRMADO:
                raise ConflictError("El pedido ya fue autorizado o rechazado")
            RequestService._validar_horario_corte([pedido.Fecha], horario_corte)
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
