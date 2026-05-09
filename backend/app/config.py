import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    service_name: str = "RentRadar AI by Hermes"
    elastic_cloud_id: str = os.getenv("ELASTIC_CLOUD_ID", "")
    elastic_endpoint: str = os.getenv("ELASTIC_ENDPOINT", "")
    elastic_api_key: str = os.getenv("ELASTIC_API_KEY", "")
    elastic_index_rentals: str = os.getenv("ELASTIC_INDEX_RENTALS", "bengaluru_rentals")
    elastic_index_areas: str = os.getenv(
        "ELASTIC_INDEX_AREAS", "bengaluru_area_intelligence"
    )
    frontend_origin: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
    llm_provider: str = os.getenv("LLM_PROVIDER", "openai")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")

    @property
    def elastic_configured(self) -> bool:
        return bool(self.elastic_api_key and (self.elastic_cloud_id or self.elastic_endpoint))

    @property
    def llm_configured(self) -> bool:
        return bool(self.llm_api_key and self.llm_model)


@lru_cache
def get_settings() -> Settings:
    return Settings()
