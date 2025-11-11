from mongoengine import Document, StringField, EmailField, IntField, DateField
from datetime import datetime

class User(Document):
    username = StringField(required=True)
    email = EmailField(required=True, unique=True)
    age = IntField(required=True)
    
    role = StringField(
        required=True, 
        choices=["cliente", "vendedor"], 
        default="cliente"
    )
    
    date_at = DateField(required=True, default=datetime.now())
    
    def to_dict(self):
        data = self.to_mongo().to_dict()
        data['_id'] = str(data['_id'])
        return data