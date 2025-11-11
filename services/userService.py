from models.User import User
from database import ConnectionMongoStandard

class UserService:
    def __init__(self):
        self.connection = ConnectionMongoStandard()

    def get_all_users(self):
        """
        Obtiene todos los usuarios de la base de datos.
        """
        try:
            users = User.objects()
            print(f"Obteniendo {len(users)} usuarios de la base de datos")
            return [user.to_dict() for user in users]
        except Exception as e:
            error_msg = f"Error getting users: {str(e)}"
            print(f"{error_msg}")
            raise Exception(error_msg)

    def create_user(self, username: str, email: str, age: int, role: str = None):
        """
        Crea un nuevo usuario en la base de datos.
        """
        try:
            print(f"   CREATE_USER llamado con:")
            print(f"   username: {username}")
            print(f"   email: {email}") 
            print(f"   age: {age}")
            print(f"   role: {role}")
            
            if role and role not in ["cliente", "vendedor"]:
                raise ValueError(f"Rol inválido: {role}. Los roles válidos son 'cliente' o 'vendedor'")
            
            user_data = {
                'username': username,
                'email': email,
                'age': age
            }
            
            if role is not None:
                user_data['role'] = role
                
            user = User(**user_data)
            user.save()
            
            user_dict = user.to_dict()
            print(f"Usuario creado exitosamente:")
            print(f"ID: {user_dict['_id']}")
            print(f"Rol final en BD: {user_dict['role']}")
            return user_dict
            
        except Exception as e:
            error_msg = f"Error creando usuario: {str(e)}"
            print(f"{error_msg}")
            raise Exception(error_msg)

    def get_user_by_id(self, user_id: str):
        """
        Devuelve el usuario como un diccionario.
        """
        try:
            print(f"Buscando usuario por ID: {user_id}")
            user = User.objects.get(id=user_id)
            user_dict = user.to_dict()
            print(f"Usuario encontrado: {user_dict['username']} - Rol: {user_dict['role']}")
            return user_dict
        except User.DoesNotExist:
            error_msg = f"User not found with ID: {user_id}"
            print(f"{error_msg}")
            raise ValueError(error_msg)
        except Exception as e:
            error_msg = f"Error getting user: {str(e)}"
            print(f"{error_msg}")
            raise Exception(error_msg)

    def get_user_by_id_object(self, user_id: str):
        """
        Devuelve el objeto User completo de MongoEngine.
        """
        try:
            print(f"Buscando objeto usuario por ID: {user_id}")
            user = User.objects.get(id=user_id)
            print(f"Objeto usuario encontrado: {user.username} - Rol: {user.role}")
            return user
        except User.DoesNotExist:
            print(f"Usuario no encontrado con ID: {user_id}")
            return None
        except Exception as e:
            error_msg = f"Error getting user object: {str(e)}"
            print(f"{error_msg}")
            raise Exception(error_msg)