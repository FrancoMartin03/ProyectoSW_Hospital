from src.core.database import db
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.personas.persona import Persona
from src.core.modelos.users.user import Usuario
from src.core.modelos.users.rol import Rol
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.historiales.historialSector import HistorialSector
from sqlalchemy.orm import joinedload
from sqlalchemy import or_, select, func
from datetime import date,datetime,time
import math
from src.core.DTOs.sector_dto import SectorEntregaDTO, SectorCreateDTO, SectorResponseDTO, SectorUpdateDTO
from src.core.DTOs.persona_dto import PersonaDTO
import re

def parsear_fecha(valor, nombrecampo): #despues poner en otro archivo e importar
    if valor is None or str(valor).strip() == '':
        return None
    try:
        return datetime.strptime(
            str(valor).strip(), "%Y-%m-%d"
        ).date()
    except ValueError:
        raise ValueError( f"La '{nombrecampo}' tiene un formato inválido (AAAA-MM-DD).")

def validar_sin_activos_para_desactivar(sector_id: int, nuevos_ids: set[int] | list[int] | None = None) -> None: #despues lo ponemos en otro archivo y lo importamos
  """Verifica que el sector no tenga usuarios o personal activos antes de permitir su desactivación.
  Lanza ValueError si se incumple la regla de negocio.
  """
  ids_set = set(nuevos_ids or [])
  # Verificamos si hay al menos un usuario activo asignado al sector
  hay_usuarios_activos = (select(1).where(Usuario.sector_id == sector_id,Usuario.habilitado.is_(True),).exists())
  # Verificamos si hay al menos una persona activa asignada al sector
  hay_personas_activas = (select(1).where(Persona.sector_id == sector_id,Persona.activo.is_(True),).exists())
  # Consulta optimizada que evalúa en una sola pasada si existe alguno
  tiene_activos = db.session.scalar(select(or_(hay_usuarios_activos, hay_personas_activas)))
  if tiene_activos or len(ids_set) > 0:
    raise ValueError( "No se puede desactivar ni eliminar el sector porque tiene usuarios y/o personal activos asignados. Desasigne o inhabilite al personal antes de desactivarlo.")

class SectorService:
    @staticmethod
    def get_jefes_disponibles(): #despues lo ponemos en otro archivo y lo importamos
        """Trae todos los usuarios con rol 'Jefe de Servicio' sin sector asignado."""
        consulta = (
            select(Usuario)
            .join(Usuario.rol)
            .where(
                func.trim(func.lower(Rol.nombre)) == "jefe de servicio",
                Usuario.sector_id.is_(None),
                Usuario.habilitado.is_(True),
            )
            .order_by(Usuario.nombreCompleto.asc())
        )
        resultado= list(db.session.scalars(consulta).all())
        return resultado
    @staticmethod #despues lo ponemos en otro archivo y lo importamos
    def get_jefes_para_edicion(sector_id: int) -> list[Usuario]:
        """Trae los jefes habilitados que estén libres (sin sector) O que ya pertenezcan a este sector puntual."""
        consulta = (
            select(Usuario)
            .join(Usuario.rol)
            .where(
                func.trim(func.lower(Rol.nombre)) == "jefe de servicio",
                Usuario.habilitado.is_(True),
                (Usuario.sector_id.is_(None)) | (Usuario.sector_id == sector_id),
            )
        )
        return list(db.session.scalars(consulta).all())
    
    @staticmethod
    def create_sector(dto: SectorCreateDTO):
        """funcion para crear un sector, primero se validan todos los datos que se pasaron en el formulario
        una vez validados se instancia un sector (hay datos que el modelo los asigna automaticamente: activo=true y las fechas en el momento en que se envia)
        luego se envia la consulta a la base de datos y se hace commit, en caso de error se hace rollback"""
        # --Validacion sobre nombre --#
        if not dto.nomb:
            raise ValueError("Debe ingresar un nombre de sector")
        nombre_limpio=dto.nomb.strip()
        if len(nombre_limpio) > 100:
            raise ValueError("El nombre ingresado supera los caracateres maximos(100)")

        if not nombre_limpio.replace(" ", "").isalpha(): #valida formato
            raise ValueError("El nombre del sector solo puede contener letras y espacios.")
        
        control = db.session.scalar(select(Sector).where(func.lower(Sector.nombre) == nombre_limpio.lower()))
        if control is not None:
            raise ValueError("Este nombre de sector ya está siendo utilizado")
        # --Validacion descripcion --#
        desc_limpia = dto.desc.strip() if dto.desc else None
        if desc_limpia and len(desc_limpia) > 255:
            raise ValueError("La descripcion supera los caracteres maximos(255)")
        # -- Validacion jefes de servicio --#
        usuarios_jefes: list[Usuario] = []
        if dto.jefes_ids:
            # por las dudas veo que no haya repetidos
            ids_unicos = list(set(dto.jefes_ids))

            consulta = (
                select(Usuario)
                .join(Rol, Usuario.rol_id == Rol.rol_id)
                .where(Usuario.user_id.in_(ids_unicos))
            )
            usuarios_encontrados = list(db.session.scalars(consulta).all())

            # Validar que existan todos los IDs recibidos
            if len(usuarios_encontrados) != len(ids_unicos):
                raise ValueError("Uno o más de los Jefes de Servicio seleccionados no existen.")

            for us in usuarios_encontrados:
                #  Validar que tengan rol 'Jefe de Servicio'
                if us.rol.nombre.strip().lower() != "jefe de servicio":
                    raise ValueError(f"El usuario '{us.nombreCompleto}' no posee el rol de Jefe de Servicio.")
                #para ver si el jefe no está deshabilitado
                if not us.habilitado:
                    raise ValueError(f"El usuario '{us.nombreCompleto}' está deshabilitado y no puede ser asignado.")

                #  Validar que no pertenezcan ya a otro sector
                if us.sector_id is not None:
                    raise ValueError(f"El usuario '{us.nombreCompleto}' ya se encuentra asignado a otro sector.")

            usuarios_jefes = usuarios_encontrados
        #instancio
        new_sector= Sector(
            nombre=nombre_limpio,
            descripcion=dto.desc,
            usuarios=usuarios_jefes
        )
        try:
            db.session.add(new_sector)
            db.session.commit()
            db.session.refresh(new_sector) #esto por las dudas porque puede ser que no esten cargados los datos que se asignan automaticamente
        except Exception as exc:
            db.session.rollback()
            raise ValueError("Error al guardar el nuevo sector")
        return SectorResponseDTO.from_entity(new_sector)
    @staticmethod
    def get_sectors(page=1, per_page=25 ,filters=None, order_by="nombre", order_dir="asc"): #lo de la pagina capaz lo saco porque son pocos sectores
        """obtiene todos los sectores con la posibilidad de usar filtros se validan algunos datos que no se validaron en controller
        y se va armando la consulta sql, se define que por default se ordena por id y ascendente
        se realiza la consulta, se generan los dtos necesarios y se devuelven los datos a mostrar junto a paginacion"""
        if filters is None:
            filters ={}

        page = max(page or 1,1)
        per_page= min(max(per_page or 25,1), 25)
        
        consulta =(select(Sector))
        if filters.get("estado") is not None:
            consulta =consulta.where(Sector.activo== filters["estado"])

        nombre = filters.get("nombre")
        if nombre:
            nombre_limpio=nombre.strip()
            if not nombre_limpio.replace(" ", "").isalpha(): #valida formato
                        raise ValueError("El nombre del sector solo puede contener letras y espacios.")
            consulta = consulta.where(Sector.nombre == nombre_limpio)

        jefe_id = filters.get("jefe_id")
        if jefe_id is not None: #valido que el id de jefe exista y que el
            jefe = db.session.scalar(select(Usuario).join(Usuario.rol)
            .where(Usuario.user_id == jefe_id,func.trim(func.lower(Rol.nombre)) == "jefe de servicio",)
            )
            if not jefe:
                raise ValueError("El Jefe de Servicio seleccionado no existe.")
            consulta = consulta.join(Sector.usuarios).where(Usuario.user_id == jefe_id)

        columnas_orden = {
          "sector_id":Sector.sector_id,
          "nombre": Sector.nombre,
          "fechacreacion": Sector.fechaCreacion
        }

        campo = order_by.lower().strip() if order_by else "sector_id"
        direccion = order_dir.lower().strip() if order_dir else "asc" #por default se pone de forma ascendente

        columna = columnas_orden.get(campo, Sector.nombre)

        if direccion == "desc":
            consulta = consulta.order_by(columna.desc())
        else:
            consulta = consulta.order_by(columna.asc())

        try:
            consulta_total = select(func.count()).select_from(consulta.subquery())
            total = db.session.execute(consulta_total).scalar_one()
        except Exception as exc:
            raise ValueError("Error al obtener el total de sectores: "+ str(exc))
        
        try:
            consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
            sectores_db = db.session.execute(consulta_paginada).scalars().all()
        except Exception as exc:
            raise ValueError("Error al obtener los sectores: " + str(exc))

        sectores_dto = [
            SectorEntregaDTO.from_entity(sector) for sector in sectores_db
        ]
        total_pages= math.ceil(total/per_page) if per_page > 0 else 1
        return {
            "total": total,
            "pages": total_pages,
            "current_page": page,
            "sectores": sectores_dto
        }
    @staticmethod
    def get_sector_by_id(sector_id):
        """obtiene un sector por su id, si hay error levanta una excepcion y devuelve un dto"""
        try:
            sector=db.session.get(Sector, sector_id)
        except Exception as exc:
            raise ValueError("Error al obtener el sector: "+ str(exc))
        return SectorEntregaDTO.from_entity(sector) if sector else None
    @staticmethod
    def get_sector_personnel(page=1, per_page=25, filters=None):
        """se obtiene el personal de un sector, junto con la fecha si se pasa,
          la cual se verifica que no haya sucedido y que tenga formato valido
          luego se arma la consulta, se define la paginacion y se devuelven los datos necesarios"""
        page=max(page or 1, 1)
        per_page= min(max(per_page or 25, 1), 25)
        #parsear_fecha, lo parsea y luego valida el formato
        fecha_val=parsear_fecha(filters.get("fecha"), "Fecha")
        if fecha_val> date.today():
            raise ValueError("La fecha ingresada aún no sucedió")
        consulta=(
            select(Persona)
            .distinct()
            .options(joinedload(Persona.tipo))
            .join(HistorialSector, Persona.dni == HistorialSector.persona_dni)
            .where(
                HistorialSector.sector_id==filters["sector"],
                Persona.activo == True,
                func.date(HistorialSector.fecha_desde) <= fecha_val,
                or_(HistorialSector.fecha_hasta.is_(None),
                    func.date(HistorialSector.fecha_hasta) >= fecha_val
                )
            )
        )
        try:
            consulta_total = select(func.count()).select_from(consulta.subquery()) #total para paginacion
            total = db.session.execute(consulta_total).scalar_one()
        except Exception as exc:
            raise ValueError("Error al obtener el total del personal del sector: "+ str(exc))

        #paginacion  
        try: 
            consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
            personas_db = db.session.execute(consulta_paginada).scalars().all()
        except Exception as exc:
            raise ValueError("Error al obtener el personal del sector: "+ str(exc))
        
        personas_dto=[
            PersonaDTO.from_entity(persona)
            for persona in personas_db
        ]
        total_pages = math.ceil(total / per_page) if per_page > 0 else 1

        return {
            "total": total,
            "pages": total_pages,
            "current_page": page,
            "personas": personas_dto
        }

    @staticmethod
    def update_sector(dto: SectorUpdateDTO):
        """Actualiza los datos del sector y sincroniza la asignación de sus jefes de servicio.
        primero se validan los datos que se enviaron por el form, valida que el nuevo nombre no exista a menos que sea el mismo que tenia el sector
        se desasignan y asignan jefes si se requiere, luego se realiza la consulta y se devuelve un dto, en caso de error salta una excepcion"""
        sector = db.session.get(Sector, dto.sector_id)
        if not sector:
            return None
        # -- Validaciones del Nombre -- 
        if not dto.nomb or not dto.nomb.strip():
            raise ValueError("Debe ingresar un nombre de sector.")
        nombre_limpio = dto.nomb.strip()
        if len(nombre_limpio) > 100:
            raise ValueError("El nombre no puede superar los 100 caracteres.")
        if not nombre_limpio.replace(" ", "").isalpha():
            raise ValueError("El nombre del sector solo puede contener letras y espacios.")
        # Validar unicidad excluyendo el propio sector que se está editando
        sector_existente = db.session.scalar(
            select(Sector).where(
            func.lower(Sector.nombre) == nombre_limpio.lower(),
            Sector.sector_id != dto.sector_id,
            )
        )
        if sector_existente:
            raise ValueError(f"Ya existe otro sector con el nombre '{nombre_limpio}'.")
        #  Validaciones de Descripción
        desc_limpia = dto.desc.strip() if dto.desc else None #esto por si se envia un string vacio
        if desc_limpia and len(desc_limpia) > 255:
            raise ValueError("La descripcion supera los caracteres maximos(255)")
        # Validación de los Jefes Seleccionados
        nuevos_ids = set(dto.jefes_ids)
        usuarios_nuevos: list[Usuario] = []
        if nuevos_ids:
            consulta = (
                select(Usuario)
                .join(Usuario.rol)
                .where(Usuario.user_id.in_(list(nuevos_ids)))
            )
            usuarios_nuevos = list(db.session.scalars(consulta).all())
            if len(usuarios_nuevos) != len(nuevos_ids):
                raise ValueError("Uno o más jefes seleccionados no existen.")
            for usr in usuarios_nuevos:
                if not usr.habilitado:
                    raise ValueError(f"El usuario '{usr.nombreCompleto}' está deshabilitado.")
                if usr.rol.nombre.strip().lower() != "jefe de servicio":
                    raise ValueError(f"El usuario '{usr.nombreCompleto}' no posee el rol 'Jefe de Servicio'.")
                # Un jefe no puede pertenecer a OTRO sector que no sea este
                if usr.sector_id is not None and usr.sector_id != dto.sector_id:
                    raise ValueError(f"El usuario '{usr.nombreCompleto}' ya pertenece a otro sector.")
        # -- Verificacion para activos -- 
        if sector.activo and not dto.activo:
            validar_sin_activos_para_desactivar(dto.sector_id,usuarios_nuevos)
        # Modifico datos
        sector.nombre = nombre_limpio
        sector.descripcion = desc_limpia
        sector.activo = dto.activo
        # Asigno y desasigno jefes
        # Obtenemos los que estaban asociados previamente a este sector
        jefes_actuales = list(db.session.scalars(select(Usuario).where(Usuario.sector_id == dto.sector_id)).all())
        # A los que se desmarcaron del formulario, les quitamos la relación
        for jefe in jefes_actuales:
            if jefe.user_id not in nuevos_ids:
                jefe.sector_id = None
        # A los marcados que no pertenecían, les asignamos este sector
        for jefe in usuarios_nuevos:
            jefe.sector_id = dto.sector_id
        sector.ultimaModificacion = datetime.now()
        try:
            db.session.commit()
            db.session.refresh(sector)
            return SectorResponseDTO.from_entity(sector)
        except Exception as exc:
            db.session.rollback()
            raise ValueError("Error al actualizar el sector.")

    @staticmethod
    def delete_sector(sector_id):
        """Elimina el sector validadndo sector, personal o pedidos asociados, buscando si existe por lo menos 1 de cada uno"
        en caso de solo tener pedidos se desactiva, sino tiene nada asociado se elimina y si ocurre algun error se levanta excepcion"""
        sector=db.session.get(Sector, sector_id)
        if not sector:
            return None
        validar_sin_activos_para_desactivar(sector_id) #movi aca esto para ver personal o usuario
        #aca veo si tiene pedidos, usuarios o personas (por si están inactivas)
        hay_pedidos = select(1).where(Pedido.sector_id == sector_id).exists()
        hay_usuarios = select(1).where(Usuario.sector_id == sector_id).exists()
        hay_personas = select(1).where(Persona.sector_id == sector_id).exists()
        hay_historial = select(1).where(HistorialSector.sector_id == sector_id).exists() #lo puse por lo de registros historicos

        tiene_asociados = db.session.scalar(
            select(or_(hay_pedidos, hay_usuarios, hay_personas, hay_historial))
        )
        if tiene_asociados:
            if not sector.activo:
                raise ValueError("El sector ya se encuentra inactivo y no se puede eliminar definitivamente porque posee registros históricos asociados.")
            try:
                sector.activo = False
                sector.ultimaModificacion = datetime.now()
                db.session.commit()
                return {"status": "success", "accion": "desactivado"}
            except Exception:
                db.session.rollback()
                raise ValueError("Ocurrió un error al intentar desactivar el sector.")
        try:
            db.session.delete(sector)
            db.session.commit()
            return {"status": "success", "accion": "eliminado"}
        except Exception:
            db.session.rollback()
            raise ValueError("Ocurrió un error al intentar eliminar el sector de la base de datos.")