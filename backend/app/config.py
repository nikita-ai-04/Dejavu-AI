from pydantic_settings import BaseSettings, SettingsConfigDict
class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    supabase_url: str = "https://wzeluhbejaabvmdqswpy.supabase.co"
    supabase_anon_key: str = "sb_publishable_YfwWP0oSxwrnZQJbym8hCw_d-_RizMV"
    supabase_service_key: str = ""   # server only: reads encrypted API keys
    supabase_jwt_secret: str = ""    # legacy HS256 projects; asymmetric keys use JWKS
    secrets_key: str = ""            # Fernet key encrypting stored OpenAI keys
    chroma_path: str = "./chroma_data"
    cors_origins: str = "http://localhost:3000"
    llm_timeout: float = 30
    local_auth_enabled: bool = False
