from models.User import User
from database import ConnectionMongoStandard
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv
import requests
import json

load_dotenv()

class NotificacionService:
    def __init__(self):
        self.connection = ConnectionMongoStandard()
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.email_from = os.getenv("EMAIL_FROM", "notificaciones@autoagencia.com")
        self.email_password = os.getenv("EMAIL_PASSWORD", "")
        
    def notificar_cliente_cotizacion_lista(self, cliente_id: str, cotizacion_info: str):
        """
        Notifica a un cliente que su cotización está lista por email y push.
        """
        try:
            cliente = User.objects.get(id=cliente_id)
            print(f"Iniciando notificación para: {cliente.username} ({cliente.email})")
            
            cotizacion_resumen = self._extraer_resumen_cotizacion(cotizacion_info)
            
            email_enviado = self._enviar_email_cotizacion(cliente, cotizacion_resumen, cotizacion_info)
            
            push_enviado = self._enviar_notificacion_push(cliente, cotizacion_resumen)
            
            if email_enviado:
                print(f"Email enviado exitosamente a {cliente.email}")
            else:
                print(f"Falló el envío de email a {cliente.email}")
                
            if push_enviado:
                print(f"Notificación push enviada a {cliente.username}")
            else:
                print(f"Notificación push no enviada (puede requerir configuración adicional)")
            
            return email_enviado or push_enviado
            
        except Exception as e:
            print(f"❌ Error notificando cliente: {e}")
            return False
    
    def _extraer_resumen_cotizacion(self, cotizacion_info: str):
        """
        Extrae un resumen legible de la cotización.
        """
        try:
            import re
            
            resumen = {
                'pago_mensual': 'No disponible',
                'plazo': 'No disponible', 
                'monto_total': 'No disponible',
                'auto_descripcion': 'Vehículo'
            }
            
            pago_match = re.search(r'Pago mensual:\s*\$?([\d,]+\.?\d*)', cotizacion_info)
            if pago_match:
                resumen['pago_mensual'] = f"${pago_match.group(1)}"
            
            plazo_match = re.search(r'Plazo:\s*(\d+)\s*meses', cotizacion_info)
            if plazo_match:
                resumen['plazo'] = f"{plazo_match.group(1)} meses"
            
            total_match = re.search(r'Total a pagar:\s*\$?([\d,]+\.?\d*)', cotizacion_info)
            if total_match:
                resumen['monto_total'] = f"${total_match.group(1)}"
            
            auto_match = re.search(r'Vehículo:\s*([^\n]+)', cotizacion_info)
            if auto_match:
                resumen['auto_descripcion'] = auto_match.group(1)
            
            return resumen
            
        except Exception as e:
            print(f"Error extrayendo resumen: {e}")
            return {
                'pago_mensual': 'Consultar con vendedor',
                'plazo': 'Consultar con vendedor',
                'monto_total': 'Consultar con vendedor', 
                'auto_descripcion': 'Vehículo'
            }
    
    def _enviar_email_cotizacion(self, cliente: User, resumen: dict, cotizacion_completa: str):
        """
        Envía un email al cliente con los detalles de su cotización.
        """
        try:
            if not self.email_password or self.email_password == "":
                print("Configuración de email no disponible. Configura EMAIL_PASSWORD en .env")
                return False
            
            subject = "✅ Tu cotización de crédito automotriz está lista"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                    .resumen {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                    .destacado {{ font-size: 1.2em; font-weight: bold; color: #2c5530; }}
                    .footer {{ text-align: center; margin-top: 30px; padding: 20px; color: #666; font-size: 0.9em; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🚗 AutoAgencia</h1>
                        <h2>Tu cotización está lista</h2>
                    </div>
                    
                    <div class="content">
                        <p>Hola <strong>{cliente.username}</strong>,</p>
                        
                        <p>Nos complace informarte que tu solicitud de cotización ha sido procesada. 
                        Un asesor se pondrá en contacto contigo para revisar los detalles.</p>
                        
                        <div class="resumen">
                            <h3>📊 Resumen de tu cotización:</h3>
                            <p><span class="destacado">Vehículo:</span> {resumen['auto_descripcion']}</p>
                            <p><span class="destacado">Pago mensual estimado:</span> {resumen['pago_mensual']}</p>
                            <p><span class="destacado">Plazo:</span> {resumen['plazo']}</p>
                            <p><span class="destacado">Total a pagar:</span> {resumen['monto_total']}</p>
                        </div>
                        
                        <p><strong>📞 Próximos pasos:</strong></p>
                        <ul>
                            <li>Un asesor se comunicará contigo en las próximas 24 horas</li>
                            <li>Prepara tu identificación oficial y comprobante de domicilio</li>
                            <li>Tendrás la oportunidad de ajustar los términos según tus necesidades</li>
                        </ul>
                        
                        <p>Si tienes alguna pregunta, no dudes en responder a este email.</p>
                        
                        <p>¡Esperamos ayudarte a conseguir el auto de tus sueños!</p>
                    </div>
                    
                    <div class="footer">
                        <p>AutoAgencia - Tu partner en movilidad</p>
                        <p>Teléfono: (555) 123-4567 | Email: contacto@autoagencia.com</p>
                        <p><small>Este es un email automático, por favor no respondas a esta dirección.</small></p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            text_content = f"""
            COTIZACIÓN DE CRÉDITO AUTOMOTRIZ - AutoAgencia
            
            Hola {cliente.username},
            
            Tu solicitud de cotización ha sido procesada. Un asesor se pondrá en contacto contigo.
            
            RESUMEN:
            - Vehículo: {resumen['auto_descripcion']}
            - Pago mensual estimado: {resumen['pago_mensual']}
            - Plazo: {resumen['plazo']}
            - Total a pagar: {resumen['monto_total']}
            
            Próximos pasos:
            1. Un asesor se comunicará contigo en 24 horas
            2. Prepara tu identificación y comprobante de domicilio
            3. Podrás ajustar los términos según tus necesidades
            
            Teléfono: (555) 123-4567
            Email: contacto@autoagencia.com
            
            Este es un email automático.
            """
            
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.email_from
            msg['To'] = cliente.email
            
            part1 = MIMEText(text_content, 'plain')
            part2 = MIMEText(html_content, 'html')
            
            msg.attach(part1)
            msg.attach(part2)
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_from, self.email_password)
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            print(f"Error enviando email: {e}")
            return False
    
    def _enviar_notificacion_push(self, cliente: User, resumen: dict):
        """
        Envía una notificación push (ejemplo con servicio externo).
        """
        try:
            app_id = os.getenv("ONESIGNAL_APP_ID")
            api_key = os.getenv("ONESIGNAL_API_KEY")
            
            if not app_id or not api_key:
                print("Configuración de notificaciones push no disponible")
                return False
            
            notification_data = {
                "app_id": app_id,
                "include_external_user_ids": [str(cliente.id)],
                "headings": {"en": "🚗 Tu cotización está lista"},
                "contents": {
                    "en": f"Pago mensual: {resumen['pago_mensual']} - {resumen['plazo']}"
                },
                "data": {
                    "tipo": "cotizacion_lista",
                    "cliente_id": str(cliente.id),
                    "auto": resumen['auto_descripcion']
                }
            }
            
            headers = {
                "Content-Type": "application/json; charset=utf-8",
                "Authorization": f"Basic {api_key}"
            }
            
            response = requests.post(
                "https://onesignal.com/api/v1/notifications",
                headers=headers,
                data=json.dumps(notification_data)
            )
            
            if response.status_code == 200:
                print(f"Notificación push enviada via OneSignal")
                return True
            else:
                print(f"Error en notificación push: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"Error en notificación push: {e}")
            return False
    
    def enviar_recordatorio_cotizacion(self, cliente_id: str):
        """
        Envía un recordatorio al cliente sobre su cotización pendiente.
        """
        try:
            cliente = User.objects.get(id=cliente_id)
            
            subject = "Recordatorio: Tu cotización de AutoAgencia"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: #4CAF50; color: white; padding: 20px; text-align: center; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>AutoAgencia</h1>
                    </div>
                    <p>Hola <strong>{cliente.username}</strong>,</p>
                    <p>Queríamos recordarte que tu cotización está siendo procesada por nuestro equipo.</p>
                    <p>Recibirás los detalles completos muy pronto.</p>
                    <p>¡Gracias por tu paciencia!</p>
                </div>
            </body>
            </html>
            """
            
            return self._enviar_email_generico(cliente.email, subject, html_content)
            
        except Exception as e:
            print(f"Error enviando recordatorio: {e}")
            return False
    
    def _enviar_email_generico(self, destinatario: str, asunto: str, contenido_html: str):
        """
        Función genérica para enviar emails.
        """
        try:
            if not self.email_password:
                return False
            
            msg = MIMEMultipart('alternative')
            msg['Subject'] = asunto
            msg['From'] = self.email_from
            msg['To'] = destinatario
            
            part = MIMEText(contenido_html, 'html')
            msg.attach(part)
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_from, self.email_password)
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            print(f"Error enviando email genérico: {e}")
            return False