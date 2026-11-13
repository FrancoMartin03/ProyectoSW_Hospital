from sqlalchemy import select, func
from src.core.database import db
from src.core.modelos.cuotas.cuota import Cuota
from src.core.modelos.sectores.sector import Sector
from src.core.enums.tipoComida_enum import TipoComida
from src.core.DTOs.quota_dto import QuotaDTO
from src.core.excepciones.excepciones import ForbiddenError, ConflictError, ValidationError, NotFoundError
from sqlalchemy.exc import IntegrityError
from src.core.validators.quotaValidator import validar_crear_cupo

class QuotaService:

    @staticmethod
    def get_paginated_quotas(page=1, per_page=25, filters=None, sector_usuario=None, sort='asc'):
        """Lista los cupos con filtros por sector y tipo de comida, ordenados por nombre de sector."""
        if filters is None:
            filters = {}

        
        #1. Consulta por todos los cupos.
        consulta = select(Cuota).join(Sector, Sector.sector_id == Cuota.sector_id)

        sector = filters.get('sector_id')
       
        #1.1 Si es jefe, solo ve su sector.
        if sector_usuario is not None:
            if sector and sector_usuario != sector:
                raise ForbiddenError("No tiene permiso para acceder a los cupos de otro sector.")
            sector = sector_usuario
        
        #2. Filtra por sector si es que hay filtro.   
        if sector:
            consulta = consulta.where(Cuota.sector_id == sector)

        #3. Filtra por tipo de comida si es que hay filtro.
        tipo_comida = filters.get('tipo_comida')
        if tipo_comida:
            if tipo_comida not in [t.value for t in TipoComida]:
                raise ValidationError("Tipo de comida no válido")
            consulta = consulta.where(Cuota.tipoComida == tipo_comida)

        #4. Ordena por nombre de sector.
        if sort not in ('asc', 'desc'):
            raise ValidationError("Ordenamiento no válido")
        orden = Sector.nombre.desc() if sort == 'desc' else Sector.nombre.asc()
        consulta = consulta.order_by(orden)

        #5. Cuenta el total de cupos para hacer la paginación.
        total = db.session.scalar(select(func.count()).select_from(consulta.subquery()))

        #6. Limita la consulta a la pagina y cantidad de elementos por pagina.
        consulta = consulta.limit(per_page).offset((page - 1) * per_page)

        #7. Ejecuta la consulta y devuelve los resultados.
        cuotas = db.session.scalars(consulta).all()
        
        return [QuotaDTO.from_entity(c) for c in cuotas], total



    @staticmethod
    def get_quota_by_id(quota_id, sector_usuario=None):
        """Devuelve el cupo o lanza NotFoundError/ForbiddenError según el recurso y sector."""
        cuota = db.session.get(Cuota, quota_id)
       
        if cuota is None:
            raise NotFoundError("Cupo no encontrado")
        
        if sector_usuario is not None and cuota.sector_id != sector_usuario:
            raise ForbiddenError("No tiene permiso para acceder a los cupos de otro sector.")
        
        return QuotaDTO.from_entity(cuota)

    @staticmethod
    def create_quota(data):
        """Crea un cupo validando sector activo, tipo de comida, cantidad y que no se repita."""
        data, errores = validar_crear_cupo(data)
        if errores:
            raise ValidationError("Datos inválidos.", campos=errores)

        # 1. saca los datos validados del cliente
        sector_id = data.get('sector_id')
        tipo_comida = data.get('tipo_comida')
        cantidad = data.get('cantidad')

        # 4. valida que el sector exista y esté activo
        sector = db.session.get(Sector, sector_id)
        if sector is None or not sector.activo:
            raise ValidationError("El sector no existe o está inactivo")

        if sector.es_residentes:
            raise ValidationError("No se pueden gestionar cupos para el sector de residentes")

        # 5. valida que no haya otro cupo con el mismo sector y tipo de comida
        existente = db.session.scalar(
            select(Cuota).where(
                Cuota.sector_id == sector_id,
                Cuota.tipoComida == tipo_comida
            )
        )
        if existente is not None:
            raise ConflictError("Ya existe un cupo para este sector y tipo de comida")

        # 6. crea el cupo y lo guarda en la base
        try:
            cuota = Cuota(sector_id=sector_id, tipoComida=tipo_comida, cupo_maximo=cantidad)
            db.session.add(cuota)
            db.session.commit()
        except IntegrityError as e:
            db.session.rollback()
            restriccion = getattr(
                getattr(e.orig,'diag', None),
            "constraint_name",
            None,
        )
            if restriccion == "uq_sector_tipo_comida":
                raise ConflictError("Ya existe un cupo para este sector y tipo de comida"
                ) from e
            raise
            
        except Exception:
            # 7. si algo falla al guardar, rollback para que la sesión quede limpia
            db.session.rollback()
            raise 
        return QuotaDTO.from_entity(cuota)
    
    @staticmethod
    def update_quota(quota_id, data):
        """Modifica un cupo"""
        # Primero se comprueba existencia, conservando la prioridad del 404.
        cuota = db.session.get(Cuota, quota_id)
        if cuota is None:
            raise NotFoundError("Cupo no encontrado")

        data, errores = validar_crear_cupo(data)
        if errores:
            raise ValidationError("Datos inválidos.", campos=errores)

        sector_id = data.get('sector_id')
        tipo_comida = data.get('tipo_comida')
        cantidad = data.get('cantidad')

        # 5. valida que el sector exista y esté activo
        sector = db.session.get(Sector, sector_id)
        if sector is None or not sector.activo:
            raise ValidationError("El sector no existe o está inactivo")

        if sector.es_residentes:
            raise ValidationError("No se pueden gestionar cupos para el sector de residentes")
        
        # 6. valida que no haya otro cupo con el mismo sector y tipo de comida
        existente = db.session.scalar(
            select(Cuota).where(
                Cuota.sector_id == sector_id,
                Cuota.tipoComida == tipo_comida,
                Cuota.cuota_id != cuota.cuota_id
            )
        )

        if existente is not None:
            raise ConflictError("Ya existe un cupo para este sector y tipo de comida") 
    

        try:
            # 9. actualiza el cupo y lo guarda en la base
            cuota.sector_id = sector_id
            cuota.tipoComida = tipo_comida
            cuota.cupo_maximo = cantidad
            
            db.session.commit()
        except IntegrityError as e:
            db.session.rollback()
            restriccion = getattr(
                getattr(e.orig,'diag', None),
            "constraint_name",
            None,
        )
            if restriccion == "uq_sector_tipo_comida":
                raise ConflictError("Ya existe un cupo para este sector y tipo de comida"
                ) from e
            raise
        except Exception:
            # 10. si algo falla al guardar, rollback: el cupo queda como estaba
            db.session.rollback()
            raise 
        
        return QuotaDTO.from_entity(cuota)


    @staticmethod
    def delete_quota(quota_id):
        """Elimina un cupo existente."""
        cuota = db.session.get(Cuota, quota_id)
        if cuota is None:
            raise NotFoundError("Cupo no encontrado")
        try:
            db.session.delete(cuota)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise 
        return True