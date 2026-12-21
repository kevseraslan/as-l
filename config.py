import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.environ.get('REVISE_DATABASE_URI')
    
    # Mail settings
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'inforeviseme@gmail.com'
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    
    # Password reset settings
    PASSWORD_RESET_EXPIRATION = timedelta(hours=1)
    
    # File upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static/uploads')
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    
    # Notification settings
    DEFAULT_REPEAT_INTERVALS = {
        'daily': timedelta(days=1),
        'weekly': timedelta(weeks=1),
        'monthly': timedelta(days=30)
    }
