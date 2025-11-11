from mongoengine import Document, StringField, DateTimeField
from datetime import datetime

class SolicitudCotizacion(Document):
    user_id = StringField(required=True)
    
    auto_info = StringField(required=True)
    monto_info = StringField(required=True)
    
    estado = StringField(required=True, default="pendiente", choices=["pendiente", "procesada"])
    fecha_creacion = DateTimeField(default=datetime.now)
    fecha_actualizacion = DateTimeField(default=datetime.now)

    def to_dict(self):
        data = self.to_mongo().to_dict()
        data['_id'] = str(data['_id'])
        data['fecha_creacion'] = self.fecha_creacion.isoformat()
        data['fecha_actualizacion'] = self.fecha_actualizacion.isoformat()
        return data