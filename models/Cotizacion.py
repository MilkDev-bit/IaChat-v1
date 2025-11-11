from mongoengine import Document, StringField, FloatField, IntField, DateTimeField
from datetime import datetime

class Cotizacion(Document):
    user_id = StringField(required=True)
    
    auto_descripcion = StringField(required=True)
    valor_auto = FloatField(required=True)
    
    monto_solicitado = FloatField(required=True)
    plazo_meses = IntField(required=True)
    
    tasa_interes_anual = FloatField(required=True)
    pago_mensual = FloatField(required=True)
    monto_total = FloatField(required=True)
    intereses_totales = FloatField(required=True)
    
    fecha_creacion = DateTimeField(default=datetime.now)
    estado = StringField(default="activa", choices=["activa", "expirada", "cancelada"])

    def to_dict(self):
        data = self.to_mongo().to_dict()
        data['_id'] = str(data['_id'])
        data['fecha_creacion'] = self.fecha_creacion.isoformat()
        return data

    def to_respuesta_string(self):
        """
        Formatea la cotización como string para la respuesta del agente.
        """
        return f"""
**COTIZACIÓN DE CRÉDITO AUTOMOTRIZ**

**Vehículo:** {self.auto_descripcion}
**Valor del auto:** ${self.valor_auto:,.2f}

**Términos del crédito:**
• Monto a financiar: ${self.monto_solicitado:,.2f}
• Plazo: {self.plazo_meses} meses
• Tasa de interés anual: {self.tasa_interes_anual * 100:.1f}%

**Resumen de pagos:**
• Pago mensual: ${self.pago_mensual:,.2f}
• Total a pagar: ${self.monto_total:,.2f}
• Intereses totales: ${self.intereses_totales:,.2f}

**Cotización generada:** {self.fecha_creacion.strftime('%d/%m/%Y %H:%M')}
"""