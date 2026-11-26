from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_title: str = 'Бронирование переговорок'
    description: str = 'Это описание сервиса'
    secret: str = 'SECRET'
    database_url: str | None = None

    model_config = SettingsConfigDict(env_file='.env')

settings = Settings()