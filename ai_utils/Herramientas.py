from langchain.tools import tool
from pydantic import BaseModel, Field
from services.ServicioCotizacion import ServicioCotizacion
from services.SolicitudCotizacionService import SolicitudCotizacionService

servicio_cotizacion = ServicioCotizacion()
solicitud_service = SolicitudCotizacionService()

class CotizacionInput(BaseModel):
    """Define las entradas para la herramienta de cotización."""
    user_id: str = Field(description="El ID del usuario (vendedor) que realiza la cotización.")
    auto_descripcion: str = Field(description="Descripción completa del auto, ej: 'Nissan Versa 2024'")
    valor_auto: float = Field(description="El valor comercial total del auto.")
    monto_solicitado: float = Field(description="El monto de dinero que el cliente quiere financiar.")
    plazo_meses: int = Field(description="El número de meses para pagar el crédito, ej: 48")

@tool("generar_cotizacion_credito", args_schema=CotizacionInput)
def generar_cotizacion_credito(user_id: str, auto_descripcion: str, valor_auto: float, 
                              monto_solicitado: float, plazo_meses: int) -> str:
    """
    (PARA VENDEDORES) Usa esta herramienta CUANDO tengas TODOS los datos para 
    calcular y guardar una cotización de crédito automotriz.
    """
    try:
        print(f"   Ejecutando herramienta de cotización para usuario: {user_id}")
        print(f"   Auto: {auto_descripcion}, Valor: {valor_auto}")
        print(f"   Monto: {monto_solicitado}, Plazo: {plazo_meses} meses")
        
        cotizacion_creada = servicio_cotizacion.crear_cotizacion(
            user_id=user_id,
            auto_descripcion=auto_descripcion,
            valor_auto=valor_auto,
            monto_solicitado=monto_solicitado,
            plazo_meses=plazo_meses
        )
        resultado = cotizacion_creada.to_respuesta_string()
        print("Cotización generada exitosamente")
        return resultado
    except ValueError as e:
        error_msg = f"Error en datos: {str(e)}"
        print(f"{error_msg}")
        return error_msg
    except Exception as e:
        error_msg = f"Error inesperado al procesar la cotización: {str(e)}"
        print(f"{error_msg}")
        return error_msg

class SolicitudInput(BaseModel):
    """Define las entradas para la herramienta de solicitud de cotización."""
    user_id: str = Field(description="El ID del cliente que solicita.")
    auto_info: str = Field(description="Texto del cliente describiendo el auto y su valor.")
    monto_info: str = Field(description="Texto del cliente describiendo el monto solicitado y el plazo.")

@tool("solicitar_cotizacion_a_vendedor", args_schema=SolicitudInput)
def solicitar_cotizacion_a_vendedor(user_id: str, auto_info: str, monto_info: str) -> str:
    """
    (PARA CLIENTES) Usa esta herramienta CUANDO el 'cliente' haya proporcionado 
    la información para su cotización. Esto guarda la solicitud en la base de datos.
    """
    try:
        print(f"Creando solicitud de cotización para cliente: {user_id}")
        
        solicitud = solicitud_service.crear_solicitud(user_id, auto_info, monto_info)
        
        print(f"--- NUEVA SOLICITUD PENDIENTE ---")
        print(f"Cliente ID: {user_id}")
        print(f"Auto: {auto_info}")
        print(f"Financiamiento: {monto_info}")
        print(f"Solicitud ID: {solicitud['_id']}")
        print(f"----------------------------------")
        
        return "¡Perfecto! He registrado tu solicitud. Un vendedor de nuestro equipo revisará tu información y te contactará muy pronto con tu cotización detallada."
        
    except Exception as e:
        error_msg = f"Error registrando solicitud: {str(e)}"
        print(f"{error_msg}")
        return error_msg

class ConsultarSolicitudesInput(BaseModel):
    """Define las entradas para consultar solicitudes pendientes."""
    user_id: str = Field(description="El ID del vendedor que consulta.")

@tool("consultar_solicitudes_pendientes", args_schema=ConsultarSolicitudesInput)
def consultar_solicitudes_pendientes(user_id: str) -> str:
    """
    (PARA VENDEDORES) Consulta las solicitudes de cotización pendientes.
    """
    try:
        print(f"Vendedor {user_id} consultando solicitudes pendientes")
        
        from services.SolicitudCotizacionService import SolicitudCotizacionService
        solicitud_service = SolicitudCotizacionService()
        
        solicitudes = solicitud_service.obtener_solicitudes_pendientes()
        
        if not solicitudes:
            return "No hay solicitudes de cotización pendientes en este momento."
        
        respuesta = f"**Solicitudes pendientes:** {len(solicitudes)}\n\n"
        
        for i, solicitud in enumerate(solicitudes, 1):
            usuario_info = f"Cliente ID: {solicitud['user_id']}"
            try:
                from services.UserService import UserService
                user_service = UserService()
                usuario = user_service.get_user_by_id(solicitud['user_id'])
                usuario_info = f"Cliente: {usuario['username']} (ID: {solicitud['user_id']})"
            except:
                pass
            
            respuesta += f"**Solicitud #{i}**\n"
            respuesta += f"• {usuario_info}\n"
            respuesta += f"• Auto: {solicitud['auto_info']}\n"
            respuesta += f"• Fecha: {solicitud['fecha_creacion'][:10]}\n\n"
        
        respuesta += "**El sistema procesará automáticamente la primera solicitud.**"
        
        print(f"Encontradas {len(solicitudes)} solicitudes pendientes")
        return respuesta
        
    except Exception as e:
        error_msg = f"Error consultando solicitudes: {str(e)}"
        print(f"{error_msg}")
        return error_msg