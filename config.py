import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

class Config:
    # Africa's Talking Configuration
    AT_API_KEY = os.getenv('AT_API_KEY', '')
    AT_USERNAME = os.getenv('AT_USERNAME', 'sandbox')
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    # Application Settings
    SMS_SHORTCODE = '12345'  # This would be your actual shortcode
    MAX_SMS_LENGTH = 160