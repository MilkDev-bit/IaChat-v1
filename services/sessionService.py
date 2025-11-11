from mongoengine import connect, disconnect
from models.Session import Session
from models.User import User
from models import Message
from dotenv import load_dotenv
from database import ConnectionMongoStandard

class SessionService:
    def __init__(self):
        self.connection = ConnectionMongoStandard()
        
    def create_session(self, user_id: str, messageLocal: str = None):
        try:
            user = User.objects.get(id=user_id)
            messages = []
            if messageLocal:
                message = Message(content=messageLocal, participant="user")
                messages.append(message)
                
            session = Session(user=user, messages=messages)
            session.save()
            return session.to_dict() if hasattr(session, 'to_dict') else session.to_mongo().to_dict()
        except User.DoesNotExist:
            raise ValueError("User not found")
        except Exception as e:
            raise Exception(f"Error creating session: {str(e)}")

    def get_sessions_by_user(self, user_id: str):
        try:
            user = User.objects.get(id=user_id)
            sessions = Session.objects(user=user)
            return [session.to_dict() if hasattr(session, 'to_dict') else session.to_mongo().to_dict() for session in sessions]
        except User.DoesNotExist:
            raise ValueError("User not found")
        except Exception as e:
            raise Exception(f"Error getting sessions: {str(e)}")

    def get_session_by_id(self, session_id: str):
        try:
            session = Session.objects.get(id=session_id)
            data = session.to_dict() if hasattr(session, 'to_dict') else session.to_mongo().to_dict()
            if session.user:
                data['user'] = session.user.to_dict() if hasattr(session.user, 'to_dict') else session.user.to_mongo().to_dict()
            return data
        except Session.DoesNotExist:
            raise ValueError("Session not found")
        except Exception as e:
            raise Exception(f"Error getting session: {str(e)}")

    def updateSession(self, session_id: str, messageLocal: str, participantLocal: str):
        try:
            session = Session.objects.get(id=session_id)
            if participantLocal not in ['user', 'bot']:
                raise ValueError("Invalid participant type")
            message = Message(content=messageLocal, participant=participantLocal)
            session.messages.append(message)
            session.save()
            return session.to_dict() if hasattr(session, 'to_dict') else session.to_mongo().to_dict()
        except Session.DoesNotExist:
            raise ValueError("Session not found")
        except Exception as e:
            raise Exception(f"Error updating session: {str(e)}")