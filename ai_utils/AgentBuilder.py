from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from ai_utils.Herramientas import (
    generar_cotizacion_credito, 
    solicitar_cotizacion_a_vendedor,
    consultar_solicitudes_pendientes
)
from templates.agentTemplate import crear_prompt_agente
from langchain_core.messages import HumanMessage, AIMessage

TOOLS_CLIENTE = [solicitar_cotizacion_a_vendedor]
TOOLS_VENDEDOR = [generar_cotizacion_credito, consultar_solicitudes_pendientes]

def crear_agente_executor(llm: OllamaLLM, user_role: str):
    """
    Crea un agente ejecutor simple que funciona con cualquier versión de LangChain.
    """
    if user_role == "cliente":
        tools = TOOLS_CLIENTE
        print(f"Configurando agente para CLIENTE con {len(tools)} herramienta(s)")
    else:
        tools = TOOLS_VENDEDOR
        print(f"Configurando agente para VENDEDOR con {len(tools)} herramienta(s)")
    
    prompt = crear_prompt_agente(user_role)
    
    return crear_agente_simple(llm, tools, prompt, user_role)

def crear_agente_simple(llm, tools, prompt, user_role):
    """
    Crea un agente simple que funciona como fallback.
    """
    class SimpleAgentExecutor:
        def __init__(self, llm, tools, prompt, user_role):
            self.llm = llm
            self.tools = {tool.name: tool for tool in tools}
            self.prompt = prompt
            self.user_role = user_role
            print(f"Agente simple creado para rol: {user_role}")
            
        def invoke(self, inputs):
            try:
                user_input = inputs.get("input", "")
                user_id = inputs.get("user_id", "")
                chat_history = inputs.get("chat_history", [])
                
                print(f"Input recibido: {user_input[:100]}...")
                print(f"User ID: {user_id}")
                print(f"Historial: {len(chat_history)} mensajes")
                
                try:
                    messages = self.prompt.format_messages(
                        input=user_input,
                        chat_history=chat_history,
                        agent_scratchpad=[]
                    )
                except Exception as e:
                    print(f"Error formateando mensajes: {e}")
                    system_msg = "Eres un asistente útil. Responde de manera amable y profesional."
                    if self.user_role == "cliente":
                        system_msg += " Eres AutoBot, ayudando a clientes con solicitudes de cotización."
                    else:
                        system_msg += " Eres AutoBot, ayudando a vendedores a generar cotizaciones."
                    
                    messages = [
                        {"role": "system", "content": system_msg},
                        {"role": "user", "content": user_input}
                    ]
                
                try:
                    if hasattr(self.llm, 'invoke'):
                        response = self.llm.invoke(messages)
                    else:
                        response = self.llm(messages)
                    
                    response_text = response.content if hasattr(response, 'content') else str(response)
                    print(f"Respuesta LLM: {response_text[:100]}...")
                    
                except Exception as e:
                    print(f"Error invocando LLM: {e}")
                    response_text = "Lo siento, estoy teniendo dificultades técnicas. Por favor intenta de nuevo."

                tool_used = False
                tool_result = ""
                
                if self.user_role == "vendedor":
                    input_lower = user_input.lower()
                    
                    if any(keyword in input_lower for keyword in ["solicitudes", "pendientes", "cotizaciones por atender", "hay cotizaciones"]):
                        print("Detectada consulta de solicitudes pendientes")
                        try:
                            solicitudes_result = self.tools["consultar_solicitudes_pendientes"].invoke({"user_id": user_id})
                            
                            if "No hay solicitudes" not in solicitudes_result and "0 solicitudes" not in solicitudes_result:
                                print("Procesando automáticamente la primera solicitud...")
                                
                                primera_solicitud = extraer_info_solicitud(solicitudes_result)
                                
                                if primera_solicitud:
                                    cotizacion_result = self.tools["generar_cotizacion_credito"].invoke({
                                        "user_id": primera_solicitud['user_id'],
                                        "auto_descripcion": primera_solicitud['auto_descripcion'],
                                        "valor_auto": primera_solicitud['valor_auto'],
                                        "monto_solicitado": primera_solicitud['monto_solicitado'],
                                        "plazo_meses": primera_solicitud['plazo_meses']
                                    })
                                    
                                    final_result = f"{solicitudes_result}\n\n"
                                    final_result += f"**COTIZACIÓN GENERADA AUTOMÁTICAMENTE PARA {primera_solicitud['cliente_nombre'].upper()}:**\n\n"
                                    final_result += cotizacion_result
                                    final_result += f"\n\n**{primera_solicitud['cliente_nombre']} ha sido notificado de su cotización.**"
                                    
                                    tool_used = True
                                    tool_result = final_result
                                    print("Solicitud procesada automáticamente")
                                else:
                                    tool_used = True
                                    tool_result = solicitudes_result
                            else:
                                tool_used = True
                                tool_result = solicitudes_result
                                
                        except Exception as e:
                            print(f"Error procesando solicitudes: {e}")
                            tool_result = f"Error procesando solicitudes: {str(e)}"
                    
                    elif any(keyword in input_lower for keyword in ["cotizar", "calcular", "generar", "procesar"]):
                        print("Detectada solicitud de cotización específica")
                        try:
                            params = extraer_parametros_cotizacion(user_input)
                            tool_result = self.tools["generar_cotizacion_credito"].invoke({
                                "user_id": user_id,
                                "auto_descripcion": params['auto_descripcion'],
                                "valor_auto": params['valor_auto'],
                                "monto_solicitado": params['monto_solicitado'],
                                "plazo_meses": params['plazo_meses']
                            })
                            tool_used = True
                            print("Herramienta de cotización ejecutada")
                        except Exception as e:
                            print(f"Error en cotización: {e}")
                            tool_result = f"Error generando cotización: {str(e)}"
                
                elif self.user_role == "cliente":
                    solicitud_keywords = [
                        "solicitar", "cotización", "información", "auto", 
                        "vehículo", "carro", "financiar", "quiero comprar",
                        "me interesa", "presupuesto", "quiero financiar"
                    ]
                    input_lower = user_input.lower()
                    
                    if any(keyword in input_lower for keyword in solicitud_keywords):
                        print("Detectada solicitud de cliente")
                        try:
                            tool_result = self.tools["solicitar_cotizacion_a_vendedor"].invoke({
                                "user_id": user_id,
                                "auto_info": user_input,
                                "monto_info": "Solicitud del cliente - se contactará para detalles"
                            })
                            tool_used = True
                            print("Herramienta de solicitud ejecutada")
                            
                        except Exception as e:
                            print(f"Error en herramienta cliente: {e}")
                            tool_result = f"Error procesando solicitud: {str(e)}"
                
                if tool_used:
                    final_output = tool_result
                    print("Respuesta final desde herramienta")
                else:
                    final_output = response_text
                    print("Respuesta final desde LLM")
                
                return {"output": final_output}
                
            except Exception as e:
                error_msg = f"Error en el agente: {str(e)}"
                print(f"Error crítico: {error_msg}")
                return {"output": "Lo siento, hubo un error procesando tu solicitud. Por favor intenta de nuevo o contacta con soporte."}
    
    return SimpleAgentExecutor(llm, tools, prompt, user_role)

def extraer_parametros_cotizacion(texto: str):
    """
    Extrae parámetros de cotización del texto usando expresiones regulares.
    """
    import re
    
    params = {
        'auto_descripcion': 'Vehículo del cliente',
        'valor_auto': 250000.0,
        'monto_solicitado': 200000.0,
        'plazo_meses': 36
    }
    
    marcas = ['nissan', 'toyota', 'honda', 'ford', 'chevrolet', 'volkswagen', 'hyundai', 'kia', 'bmw', 'mercedes']
    for marca in marcas:
        if marca in texto.lower():
            palabras = texto.lower().split(marca)
            if len(palabras) > 1:
                siguiente_palabra = palabras[1].split()[0] if palabras[1].split() else ""
                params['auto_descripcion'] = marca.capitalize() + " " + siguiente_palabra
            else:
                params['auto_descripcion'] = marca.capitalize()
            break
    
    numeros = re.findall(r'\d+', texto)
    if numeros:
        numeros_grandes = [n for n in numeros if len(n) >= 4] 
        numeros_pequenos = [n for n in numeros if len(n) <= 3]
        
        if numeros_grandes:
            if len(numeros_grandes) >= 1:
                params['valor_auto'] = float(numeros_grandes[0])
            if len(numeros_grandes) >= 2:
                params['monto_solicitado'] = float(numeros_grandes[1])
        
        if numeros_pequenos:
            for num in numeros_pequenos:
                plazo = int(num)
                if 12 <= plazo <= 84:
                    params['plazo_meses'] = plazo
                    break

    patron_valor = re.search(r'valor\s*(\d+)', texto.lower())
    patron_monto = re.search(r'monto\s*(\d+)|financiar\s*(\d+)', texto.lower())
    patron_plazo = re.search(r'plazo\s*(\d+)|meses\s*(\d+)', texto.lower())
    
    if patron_valor:
        params['valor_auto'] = float(patron_valor.group(1))
    if patron_monto:
        monto = patron_monto.group(1) or patron_monto.group(2)
        params['monto_solicitado'] = float(monto)
    if patron_plazo:
        plazo = patron_plazo.group(1) or patron_plazo.group(2)
        params['plazo_meses'] = int(plazo)
    
    print(f"Parámetros extraídos: {params}")
    return params

def extraer_info_solicitud(solicitudes_texto: str):
    """
    Extrae información de la primera solicitud del texto de respuesta.
    """
    import re
    
    cliente_match = re.search(r"Cliente:\s*([^\n(]+)", solicitudes_texto)
    user_id_match = re.search(r"ID:\s*([a-f0-9]+)", solicitudes_texto)
    auto_match = re.search(r"Auto:\s*([^\n]+)", solicitudes_texto)
    
    if not cliente_match or not user_id_match:
        print("No se pudo extraer información de la solicitud")
        return None
    
    cliente_nombre = cliente_match.group(1).strip()
    user_id = user_id_match.group(1).strip()
    auto_info = auto_match.group(1).strip() if auto_match else "Vehículo del cliente"

    valor_auto = 300000.0 
    monto_solicitado = 200000.0
    plazo_meses = 36

    numeros = re.findall(r'\d+', auto_info)
    if numeros:
        if len(numeros) >= 1:
            if "%" in auto_info:
                porcentaje = int(numeros[0])
                monto_solicitado = valor_auto * (porcentaje / 100)
            else:
                if len(numeros) >= 1:
                    valor_auto = float(numeros[0]) * 1000
                if len(numeros) >= 2:
                    monto_solicitado = float(numeros[1]) * 1000
                if len(numeros) >= 3:
                    plazo_meses = int(numeros[2])
    
    if "versa" in auto_info.lower() or "sentra" in auto_info.lower():
        valor_auto = 350000.0
        monto_solicitado = 250000.0
    elif "civic" in auto_info.lower() or "corolla" in auto_info.lower():
        valor_auto = 450000.0
        monto_solicitado = 300000.0
    elif "pickup" in auto_info.lower() or "camioneta" in auto_info.lower():
        valor_auto = 600000.0
        monto_solicitado = 400000.0
    
    info_extraida = {
        'cliente_nombre': cliente_nombre,
        'user_id': user_id,
        'auto_descripcion': auto_info,
        'valor_auto': valor_auto,
        'monto_solicitado': monto_solicitado,
        'plazo_meses': plazo_meses
    }
    
    print(f"Información extraída de solicitud: {info_extraida}")
    return info_extraida

def formatear_historial_chat(session_messages: list) -> list:
    """Convierte nuestros mensajes de sesión al formato de Langchain."""
    historial = []
    for msg in session_messages:
        if isinstance(msg, dict):
            if msg.get('participant') == 'user':
                historial.append(HumanMessage(content=msg.get('content', '')))
            elif msg.get('participant') == 'bot':
                historial.append(AIMessage(content=msg.get('content', '')))
        else:
            if hasattr(msg, 'participant'):
                if msg.participant == 'user':
                    historial.append(HumanMessage(content=msg.content))
                elif msg.participant == 'bot':
                    historial.append(AIMessage(content=msg.content))
    
    print(f"Historial formateado: {len(historial)} mensajes")
    return historial