from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
    database_url: str = 'sqlite:///./local.db'
    ai_provider: str = 'demo'
    ai_api_key: str = ''
    ai_model: str = ''
    whatsapp_provider: str = "selenium"
    gateway_url: str = "http://gateway:3000"
    gateway_token: str = ""
    whatsapp_token: str = ''
    whatsapp_phone_id: str = ''
    whatsapp_verify_token: str = ''
    whatsapp_app_secret: str = ''
    whatsapp_api_version: str = 'v23.0'
    demo_token: str = ''
    admin_token: str = ""
    redis_url: str = "redis://localhost:6379/0"
    support_url: str = ""
    creator_phone: str = ""
    creator_instagram: str = "orafael.smoura"
    creator_share_contact: bool = False
    donations_enabled: bool = False
    pix_key: str = ""
    pix_receiver_name: str = ""
    pix_receiver_city: str = "RECIFE"

settings = Settings()
