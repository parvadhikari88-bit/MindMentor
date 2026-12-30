
import os
from pathlib import Path
from dotenv import load_dotenv

# Load server/.env
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)

class Config:
    # Supabase Configuration
    SUPABASE_URL = os.environ.get('SUPABASE_URL')
    SUPABASE_KEY = os.environ.get('SUPABASE_KEY')

    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY')

    # ML Model Configuration
    MODEL_PATH = os.environ.get(
        'MODEL_PATH',
        'models/mental_health_model.pkl'
    )

    # Other app settings
    DEBUG = os.environ.get('FLASK_ENV') == 'development'

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
