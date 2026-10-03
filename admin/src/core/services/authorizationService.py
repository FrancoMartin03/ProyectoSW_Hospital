from core.enums.pedido_enum import EstadoPedido
from core.modelos.pedidos.pedido import Pedido
from core.modelos.solicitudes.solicitudComida import SolicitudComida
from core.modelos.autorizaciones.autorizacion import Autorizacion
from core.database import db
from datetime import datetime


class AuthorizactionService:

    @staticmethod
    def get_requests():
        "Obtiene todas las solicitudes de autorización de pedidos."

    @staticmethod
    def get_request_by_id(request_id: int):
        "Obtiene una solicitud de autorización específica por su ID."
        pedido = db.session.get(Pedido, request_id)

        # esto lo tiene que manejar el controller para devolver un 404
        if pedido is None:
            raise ValueError(f"No se encontró la solicitud con ID {request_id}") 

        return pedido
    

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

        #Buscamos el pedido
        pedido = db.session.get(Pedido, request_id)
        if pedido is None:
            raise ValueError(f"No se encontró la solicitud con ID {request_id}")

        #Solo autorizamos pedidos confirmados
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise ValueError(f"El pedido ya fue autorizado o rechazado, no está confirmado")

        #Obtenemos todas las solicitudes del pedido 
        # Esto está bien hacerlo acá y así?
        solicitudes = SolicitudComida.query.filter_by(pedido_id=request_id).all()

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
            pedido_id = pedido.pedido_id,
            usuario_id=user_id,
            fechaHora=datetime.now()
        )

        db.session.add(autorizacion)
        db.session.flush()  # Esto es para obtener el ID de la autorización antes de hacer commit
        # flush sirve para simular un commit y asi poder obtener un id de la autorización antes de hacer commit, para poder usarlo en las solicitudes

        cantidad_autorizadas = 0

        #Vamos a procesar cada decision nominadamente
        for decision in decisions:
            solicitud_id = decision["solicitud_id"] # esto es el id de la solicitud que estamos procesando
            esta_autorizada = decision["autorizada"] # esto es un booleano que indica si la solicitud está autorizada o no

            solicitud = solicitudes_por_id[solicitud_id] # obtenemos la solicitud correspondiente al id de la decision

            #esta validacion tambien evita autorizar solicitudes de otro pedido
            if solicitud is None:
                db.session.rollback()  # Rollback en caso de error
                raise ValueError(f"No se encontró la solicitud con ID {solicitud_id} para el pedido {request_id}")

            if esta_autorizada:
                solicitud.autorizacion_id = autorizacion.autorizacion_id #esto es para vincular la solicitud con la autorización que acabamos de crear
                cantidad_autorizadas += 1
            else:
                solicitud.autorizacion_id = None  # No vinculamos la solicitud con la autorización si no está autorizada    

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
        except Exception:
            db.session.rollback()  # Rollback en caso de error
            raise

        return autorizacion

    
            


    @staticmethod
    def reject_request(request_id: int, user_id: int):
        "Rechaza una solicitud de autorización específica."

    