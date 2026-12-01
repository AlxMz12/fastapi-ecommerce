from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    # string de conexion con la base de datos
    database_url: str = 'postgresql+psycopg://username:password@localhost:5432/db_name'

    # Configuracion de JWT (el secreto es obligatorio y solo se lee desde el entorno)
    jwt_secret: str
    jwt_algorithm: str = 'HS256'
    jwt_expiration_minutes: int = 60

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()
