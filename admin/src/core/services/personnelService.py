from src.core.database import db
from src.core.modelos.personas.persona import Persona
from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from sqlalchemy import select, func, or_
import math
import re

class PersonnelService:

    @staticmethod
    def get_paginated_personnel(page=1, per_page=25, filters=None, user_role=None, user_sector_id=None):
        """Lista el personal aplicando paginación, filtros y reglas de rol (Jefe de Servicio / Alimentación / Comedor)."""
        query = select(Persona)

        if filters is None:
            filters = {}

        # Filtro de estado por defecto (activos)
        if 'activo' not in filters or filters['activo'] is None:
            filters['activo'] = True

        if filters.get('activo') is not None:
            query = query.where(Persona.activo == filters['activo'])

        if filters.get('dni'):
            query = query.where(Persona.dni.ilike(f"%{filters['dni']}%"))

        if filters.get('nombre'):
            term = f"%{filters['nombre']}%"
            query = query.where(
                or_(
                    Persona.nombreCompleto.ilike(term)
                )
            )

        if filters.get('tipo_id'):
            query = query.where(Persona.tipo_id == filters['tipo_id'])

        # Reglas de negocio segun el rol del usuario 
        if user_role == 'Jefe de Servicio':
            # El Jefe de Servicio ve el personal de su propio sector y los Residentes de cualquier sector
            tipo_residente = db.session.scalar(select(TipoPersona).filter(TipoPersona.TipoPersona.ilike('%Residente%')))
            residente_id = tipo_residente.tipo_persona_id if tipo_residente else None

            if residente_id:
                query = query.where(
                    or_(
                        Persona.sector_id == user_sector_id,
                        Persona.tipo_id == residente_id
                    )
                )
            else:
                query = query.where(Persona.sector_id == user_sector_id)
            
            if filters.get('sector_id'):
                if int(filters['sector_id']) != int(user_sector_id):
                    pass
        else:
            # Administrador / Servicio de Alimentación / Comedor pueden filtrar por cualquier sector
            if filters.get('sector_id'):
                query = query.where(Persona.sector_id == filters['sector_id'])

        # Ordenamiento
        sort_by = filters.get('sort_by', 'nombreCompleto')
        direction = filters.get('direction', 'asc')

        order_col = Persona.nombreCompleto if sort_by == 'nombre' else Persona.dni if sort_by == 'dni' else Persona.fechaCreacion

        if direction == 'desc':
            query = query.order_by(order_col.desc())
        else:
            query = query.order_by(order_col.asc())

        total = db.session.scalar(select(func.count()).select_from(query.subquery())) or 0
        offset_val = (page - 1) * per_page
        
        items = db.session.scalars(query.offset(offset_val).limit(per_page)).all()
        total_pages = math.ceil(total / per_page) if per_page > 0 else 1

        return {
            "total": total,
            "pages": total_pages,
            "current_page": page,
            "personnel": items
        }

    @staticmethod
    def get_person_by_dni(dni: str):
        """Obtiene una persona por su DNI (Clave Primaria)."""
        return db.session.get(Persona, dni)

    @staticmethod
    def create_person(data: dict, user_role=None, user_sector_id=None):
        """Crea un nuevo registro de personal validando reglas de negocio y tipos."""
        dni = str(data.get('dni', '')).strip()
        nombre_completo = str(data.get('nombreCompleto', '')).strip()
        tipo_id = data.get('tipo_id')
        tipo_menu_id = data.get('tipoMenu_id') or data.get('tipo_menu_id')
        sector_id = data.get('sector_id')

        if not dni or not nombre_completo:
            raise ValueError("El DNI y el nombre completo son obligatorios.")
        
        dni_limpio = re.sub(r'\D', '', dni)
        if not (7 <= len(dni_limpio) <= 8):
            raise ValueError("El DNI debe contener entre 7 y 8 dígitos.")

        # Verifica que el DNI sea unico
        if db.session.get(Persona, dni_limpio):
            raise ValueError("Ya existe una persona registrada con el DNI ingresado.")

        if not tipo_id:
            raise ValueError("El tipo de personal es obligatorio.")
        
        tipo_persona_obj = db.session.get(TipoPersona, tipo_id)
        if not tipo_persona_obj:
            raise ValueError("El tipo de personal especificado no existe.")

        if not tipo_menu_id:
            raise ValueError("El tipo de menú predeterminado es obligatorio.")
        
        if not db.session.get(TipoMenu, tipo_menu_id):
            raise ValueError("El tipo de menú seleccionado no existe.")

        is_residente = "residente" in tipo_persona_obj.TipoPersona.lower()

        # Reglas por Rol
        if user_role == 'Jefe de Servicio':
            if is_residente:
                raise ValueError("Los Jefes de Servicio no pueden registrar personal de tipo Residente.")
            sector_id = user_sector_id
            if not sector_id:
                raise ValueError("El usuario no tiene un sector asignado para registrar personal.")
        else:
            if is_residente:
                sector_id = None  
            else:
                if not sector_id:
                    raise ValueError("El personal fijo requiere un sector asignado.")
                if not db.session.get(Sector, sector_id):
                    raise ValueError("El sector seleccionado no existe.")

        new_person = Persona(
            dni=dni_limpio,
            nombreCompleto=nombre_completo,
            tipo_id=int(tipo_id),
            tipoMenu_id=int(tipo_menu_id), 
            sector_id=int(sector_id) if sector_id else None,
            activo=True
        )

        db.session.add(new_person)
        db.session.commit()
        return new_person

    @staticmethod
    def update_person(dni: str, data: dict, user_role=None, user_sector_id=None):
        """Actualiza los datos de una persona aplicando validaciones de rol y sector."""
        person = db.session.get(Persona, dni)
        if not person:
            raise ValueError("La persona que intenta modificar no existe.")

        # Validar permisos si es Jefe de Servicio
        if user_role == 'Jefe de Servicio':
            tipo_obj = db.session.get(TipoPersona, person.tipo_id)
            if tipo_obj and "residente" in tipo_obj.TipoPersona.lower():
                raise ValueError("No cuenta con permisos para modificar personal de tipo Residente.")
            if person.sector_id != user_sector_id:
                raise ValueError("No puede modificar personal perteneciente a otro sector.")

        nuevo_nombre = data.get('nombreCompleto')
        if nuevo_nombre:
            person.nombreCompleto = str(nuevo_nombre).strip()

        nuevo_tipo_id = data.get('tipo_id')
        if nuevo_tipo_id:
            tipo_obj = db.session.get(TipoPersona, nuevo_tipo_id)
            if not tipo_obj:
                raise ValueError("El tipo de personal especificado no existe.")
            
            is_residente = "residente" in tipo_obj.TipoPersona.lower()
            person.tipo_id = int(nuevo_tipo_id)

            if is_residente:
                person.sector_id = None  
            else:
                nuevo_sector = data.get('sector_id')
                if user_role == 'Jefe de Servicio':
                    person.sector_id = user_sector_id
                elif nuevo_sector:
                    if not db.session.get(Sector, nuevo_sector):
                        raise ValueError("El sector indicado no existe.")
                    person.sector_id = int(nuevo_sector)

        nuevo_menu_id = data.get('tipoMenu_id') or data.get('tipo_menu_id')
        if nuevo_menu_id:
            if not db.session.get(TipoMenu, nuevo_menu_id):
                raise ValueError("El tipo de menú especificado no existe.")
            person.tipoMenu_id = int(nuevo_menu_id) 

        if data.get('activo') is not None:
            person.activo = bool(data.get('activo'))

        db.session.commit()
        return person

    @staticmethod
    def get_all_personnel_types():
        """Obtiene todos los tipos de personal predefinidos."""
        return db.session.scalars(select(TipoPersona)).all()

    @staticmethod
    def get_all_menu_types():
        """Obtiene todos los tipos de menú disponibles."""
        return db.session.scalars(select(TipoMenu)).all()

    @staticmethod
    def delete_or_deactivate_person(dni: str, user_role=None, user_sector_id=None):
        """Elimina físicamente si no tiene registros históricos, o realiza baja lógica (activo = False) en caso contrario."""
        person = db.session.get(Persona, dni)
        if not person:
            raise ValueError("La persona no existe.")

        if user_role == 'Jefe de Servicio':
            if person.sector_id != user_sector_id:
                raise ValueError("No puede operar sobre personal de otro sector.")
            tipo_obj = db.session.get(TipoPersona, person.tipo_id)
            if tipo_obj and "residente" in tipo_obj.TipoPersona.lower():
                raise ValueError("No puede modificar ni eliminar personal residente.")

        try:
            has_relations = len(person.solicitudes) > 0 or len(person.entregas) > 0
            
            if has_relations:
                person.activo = False
                db.session.commit()
                return {"status": "deactivated", "message": "La persona tiene registros históricos asociados; se ha aplicado desactivación lógica."}
            else:
                db.session.delete(person)
                db.session.commit()
                return {"status": "deleted", "message": "Persona eliminada definitivamente con éxito."}
        except Exception:
            db.session.rollback()
            person.activo = False
            db.session.commit()
            return {"status": "deactivated", "message": "Se produjo un error al verificar dependencias; se ha desactivado lógicamente."}