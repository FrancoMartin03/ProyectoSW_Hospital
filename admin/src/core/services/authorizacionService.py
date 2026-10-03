class AuthorizactionService:

    @staticmethod
    def get_requests():
        "Obtiene todas las solicitudes de autorización de pedidos."

    @staticmethod
    def get_request_by_id(request_id: int):
        "Obtiene una solicitud de autorización específica por su ID."

    @staticmethod
    def authorize_request(request_id: int, user_id: int):
        "Autoriza una solicitud de autorización específica."

    @staticmethod
    def reject_request(request_id: int, user_id: int):
        "Rechaza una solicitud de autorización específica."

        