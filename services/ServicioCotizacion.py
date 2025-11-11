from models.Cotizacion import Cotizacion
from models.User import User
from mongoengine import DoesNotExist
import math
from services.NotificacionService import NotificacionService

class ServicioCotizacion:
    def __init__(self):
        self.notificacion_service = NotificacionService()

    def crear_cotizacion(self, user_id: str, auto_descripcion: str, valor_auto: float, 
                        monto_solicitado: float, plazo_meses: int):
        """
        Crea una cotización de crédito automotriz con cálculo de pagos mensuales.
        """
        try:
            user = User.objects.get(id=user_id)
            if not user:
                raise ValueError("Usuario no encontrado")

            if monto_solicitado <= 0:
                raise ValueError("El monto solicitado debe ser mayor a 0")
            
            if plazo_meses <= 0:
                raise ValueError("El plazo en meses debe ser mayor a 0")
            
            if monto_solicitado > valor_auto:
                raise ValueError("El monto solicitado no puede ser mayor al valor del auto")

            tasa_interes_anual = 0.12
            tasa_interes_mensual = tasa_interes_anual / 12
            
            if tasa_interes_mensual > 0:
                pago_mensual = monto_solicitado * (tasa_interes_mensual * math.pow(1 + tasa_interes_mensual, plazo_meses)) / (math.pow(1 + tasa_interes_mensual, plazo_meses) - 1)
            else:
                pago_mensual = monto_solicitado / plazo_meses

            pago_mensual = round(pago_mensual, 2)
            monto_total = round(pago_mensual * plazo_meses, 2)
            intereses_totales = round(monto_total - monto_solicitado, 2)

            cotizacion = Cotizacion(
                user_id=user_id,
                auto_descripcion=auto_descripcion,
                valor_auto=valor_auto,
                monto_solicitado=monto_solicitado,
                plazo_meses=plazo_meses,
                tasa_interes_anual=tasa_interes_anual,
                pago_mensual=pago_mensual,
                monto_total=monto_total,
                intereses_totales=intereses_totales
            )
            
            cotizacion.save()

            try:
                cotizacion_resumen = cotizacion.to_respuesta_string()
                self.notificacion_service.notificar_cliente_cotizacion_lista(user_id, cotizacion_resumen)
            except Exception as e:
                print(f"Error en notificación: {e}")

            return cotizacion

        except DoesNotExist:
            raise ValueError("Usuario no encontrado")
        except Exception as e:
            raise Exception(f"Error al crear la cotización: {str(e)}")

    def obtener_cotizaciones_por_usuario(self, user_id: str):
        """
        Obtiene todas las cotizaciones de un usuario.
        """
        try:
            cotizaciones = Cotizacion.objects(user_id=user_id)
            return [cotizacion.to_dict() for cotizacion in cotizaciones]
        except Exception as e:
            raise Exception(f"Error al obtener cotizaciones: {str(e)}")

    def obtener_cotizacion_por_id(self, cotizacion_id: str):
        """
        Obtiene una cotización específica por ID.
        """
        try:
            cotizacion = Cotizacion.objects.get(id=cotizacion_id)
            return cotizacion.to_dict()
        except DoesNotExist:
            raise ValueError("Cotización no encontrada")
        except Exception as e:
            raise Exception(f"Error al obtener cotización: {str(e)}")