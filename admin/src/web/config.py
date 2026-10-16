import os

class Config:
	SECRET_KEY = os.environ.get('SECRET_KEY', 'mysecretkey')
	TESTING = False
	SESSION_TYPE = 'filesystem'
	SESSION_PERMANENT = False
	SESSION_FILE_DIR = os.path.join(os.getcwd(), 'flask_session')

	#Para el modo mantenimiento
	MAINTENANCE_MODE = False 
	MAINTENANCE_MESSAGE = "El sistema se encuentra en mantenimiento programado. Por favor, intente más tarde."
	
class DevelopmentConfig(Config):
	TESTING = True
	DB_USER = os.environ.get('DB_USER', 'admin')
	DB_PASSWORD = os.environ.get('DB_PASSWORD', 'admin')
	DB_HOST = os.environ.get('DB_HOST', 'localhost')
	DB_PORT = os.environ.get('DB_PORT', '5432')
	DB_NAME = os.environ.get('DB_NAME', 'mydatabase')
	SQLALCHEMY_ENGINES = {
		'default': f'postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
	}

# Obtenemos la URL de Vault y aseguramos el formato del driver psycopg
prod_url = os.environ.get('URL') or os.environ.get('DATABASE_URL', '')
if prod_url.startswith('postgresql://'):
    prod_url = prod_url.replace('postgresql://', 'postgresql+psycopg://', 1)

class ProductionConfig(Config):
	SQLALCHEMY_ENGINES = {
		'default': prod_url
	}
	
class TestingConfig(Config):
	TESTING = True
	
config = {
	'development': DevelopmentConfig,
	'production': ProductionConfig,
	'testing': TestingConfig,
}