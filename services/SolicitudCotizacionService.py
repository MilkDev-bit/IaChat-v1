from models.SolicitudCotizacion import SolicitudCotizacion
from database import ConnectionMongoStandard

class SolicitudCotizacionService:
    def __init__(self):
        self.connection = ConnectionMongoStandard()

    def crear_solicitud(self, user_id: str, auto_info: str, monto_info: str):
        """
        Crea una nueva solicitud de cotización pendiente.
        """
        try:
            solicitud = SolicitudCotizacion(
                user_id=user_id,
                auto_info=auto_info,
                monto_info=monto_info,
                estado="pendiente"
            )
            solicitud.save()
            print(f"Solicitud creada para usuario {user_id}")
            return solicitud.to_dict()
        except Exception as e:
            print(f"Error creando solicitud: {e}")
            raise Exception(f"Error creando solicitud: {str(e)}")

    def obtener_solicitudes_pendientes(self):
        """
        Obtiene todas las solicitudes pendientes.
        """
        try:
            solicitudes = SolicitudCotizacion.objects(estado="pendiente")
            print(f"Encontradas {len(solicitudes)} solicitudes pendientes")
            return [solicitud.to_dict() for solicitud in solicitudes]
        except Exception as e:
            print(f"Error obteniendo solicitudes: {e}")
            return []

    def obtener_solicitudes_por_usuario(self, user_id: str):
        """
        Obtiene las solicitudes de un usuario específico.
        """
        try:
            solicitudes = SolicitudCotizacion.objects(user_id=user_id)
            return [solicitud.to_dict() for solicitud in solicitudes]
        except Exception as e:
            raise Exception(f"Error obteniendo solicitudes del usuario: {str(e)}")

    def marcar_como_procesada(self, solicitud_id: str):
        """
        Marca una solicitud como procesada.
        """
        try:
            solicitud = SolicitudCotizacion.objects.get(id=solicitud_id)
            solicitud.estado = "procesada"
            solicitud.save()
            return solicitud.to_dict()
        except Exception as e:
            raise Exception(f"Error actualizando solicitud: {str(e)}")