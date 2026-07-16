from pydantic_settings import BaseSettings
from pydantic import SecretStr

class Settings(BaseSettings):

    DB_DIALECT : str
    DB_DRIVER : str
    DB_USER : str
    DB_PASSWORD : str
    DB_HOST : str
    DB_PORT : int
    DB_NAME : str
    
    SECRET_KEY :SecretStr
    algorithm: str ="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10

    MANAGER_NAME : str
    MANAGER_MAIL : str
    MANAGER_PASSWORD : str

    AWS_ACCESS_KEY_ID:str
    AWS_SECRET_ACCESS_KEY:str
    AWS_DEFAULT_REGION:str
    SOURCE_EMAIL:str

    GROQ_API_KEY : str
    class Config:
        env_file=".env"
        
    def get_db_url(self) ->str:
        return(f"{self.DB_DIALECT}+{self.DB_DRIVER}://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}")
    
settings = Settings()
