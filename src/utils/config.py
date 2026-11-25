from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from sqlalchemy import URL


class Settings(BaseSettings):
    DB_DIALECT: str
    DB_DRIVER: str
    DB_USER: str
    DB_PASSWORD: SecretStr
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str

    SECRET_KEY: SecretStr
    algorithm: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    MANAGER_NAME: str
    MANAGER_MAIL: str
    MANAGER_PASSWORD: SecretStr
    GROQ_API_KEY: SecretStr

    AWS_ACCESS_KEY_ID: str | None = None
    AWS_SECRET_ACCESS_KEY: SecretStr | None = None
    AWS_DEFAULT_REGION: str = "ap-south-1"
    S3_BUCKET: str | None = None
    SOURCE_EMAIL: str | None = None

    FRONTEND_URL: str = "http://localhost:5500"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def get_db_url(self) -> URL:
        return URL.create(
            drivername=f"{self.DB_DIALECT}+{self.DB_DRIVER}",
            username=self.DB_USER,
            password=self.DB_PASSWORD.get_secret_value(),
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        )


settings = Settings()