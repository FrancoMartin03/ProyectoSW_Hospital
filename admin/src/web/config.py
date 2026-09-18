import os #para leer desde las variables de entorno que necesitamos

# clase que define la configuración básica para que en producción funcione.
class Config:
	SECRET_KEY = os.environ.get('SECRET_KEY', 'mysecretkey')
	TESTING = False
	SESSION_TYPE = 'filesystem'
	
class DevelopmentConfig(Config):
	TESTING = True #O debug? ES TRUE PQ ESTOY EN MODO DESARROLLO
	
class ProductionConfig(Config):
	pass #acá no quiero hacer nada (no podemos dejarlo vacío)
	
class TestingConfig(Config):
	TESTING = True
	
config = {
	'development': DevelopmentConfig,
	'production': ProductionConfig,
	'testing': TestingConfig,
}