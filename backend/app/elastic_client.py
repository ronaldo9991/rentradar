from typing import Dict, List, Optional

from app.config import Settings, get_settings
from app.sample_data import AREA_INTELLIGENCE, SAMPLE_RENTALS

try:
    from elasticsearch import Elasticsearch
except Exception:  # pragma: no cover - import guard for local fallback mode
    Elasticsearch = None


class ElasticClient:
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or get_settings()
        self._client = None
        self._last_error = None

    @property
    def configured(self) -> bool:
        return bool(Elasticsearch and self.settings.elastic_configured)

    @property
    def client(self):
        if not self.configured:
            return None
        if self._client is None:
            try:
                kwargs = {
                    "api_key": self.settings.elastic_api_key,
                    "request_timeout": 20,
                    "retry_on_timeout": True,
                    "max_retries": 2,
                }
                if self.settings.elastic_cloud_id:
                    kwargs["cloud_id"] = self.settings.elastic_cloud_id
                elif self.settings.elastic_endpoint:
                    kwargs["hosts"] = [self.settings.elastic_endpoint]
                self._client = Elasticsearch(**kwargs)
            except Exception as exc:
                self._last_error = str(exc)
                self._client = None
        return self._client

    def create_indexes(self) -> str:
        es = self.client
        if not es:
            return "sample"

        rental_mapping = {
            "mappings": {
                "properties": {
                    "id": {"type": "keyword"},
                    "area": {"type": "keyword"},
                    "bhk": {"type": "integer"},
                    "rent": {"type": "integer"},
                    "deposit": {"type": "integer"},
                    "sqft": {"type": "integer"},
                    "furnishing": {"type": "keyword"},
                    "property_type": {"type": "keyword"},
                    "description": {"type": "text"},
                    "source": {"type": "keyword"},
                    "risk_notes": {"type": "text"},
                }
            }
        }
        area_mapping = {
            "mappings": {
                "properties": {
                    "area": {"type": "keyword"},
                    "avg_1bhk": {"type": "integer"},
                    "avg_2bhk": {"type": "integer"},
                    "avg_3bhk": {"type": "integer"},
                    "deposit_norm_months": {"type": "keyword"},
                    "traffic_level": {"type": "keyword"},
                    "metro_access": {"type": "keyword"},
                    "startup_proximity": {"type": "keyword"},
                    "water_reliability": {"type": "keyword"},
                    "safety_score": {"type": "integer"},
                    "notes": {"type": "text"},
                }
            }
        }

        try:
            if not es.indices.exists(index=self.settings.elastic_index_rentals):
                es.indices.create(
                    index=self.settings.elastic_index_rentals, body=rental_mapping
                )
            if not es.indices.exists(index=self.settings.elastic_index_areas):
                es.indices.create(index=self.settings.elastic_index_areas, body=area_mapping)
            return "elastic"
        except Exception as exc:
            self._last_error = str(exc)
            return "sample"

    def seed(self) -> Dict:
        source = self.create_indexes()
        es = self.client if source == "elastic" else None
        if not es:
            return {
                "status": "ok",
                "rentals_indexed": len(SAMPLE_RENTALS),
                "areas_indexed": len(AREA_INTELLIGENCE),
                "data_source": "sample",
            }

        for doc in SAMPLE_RENTALS:
            es.index(
                index=self.settings.elastic_index_rentals,
                id=doc["id"],
                document=doc,
                refresh=False,
            )
        for doc in AREA_INTELLIGENCE:
            es.index(
                index=self.settings.elastic_index_areas,
                id=doc["area"].lower().replace(" ", "-"),
                document=doc,
                refresh=False,
            )
        es.indices.refresh(index=self.settings.elastic_index_rentals)
        es.indices.refresh(index=self.settings.elastic_index_areas)
        return {
            "status": "ok",
            "rentals_indexed": len(SAMPLE_RENTALS),
            "areas_indexed": len(AREA_INTELLIGENCE),
            "data_source": "elastic",
        }

    def search_rentals(self, area: Optional[str], bhk: Optional[int]) -> List[Dict]:
        es = self.client
        if es and area:
            filters = [{"term": {"area": area}}]
            if bhk:
                filters.append({"term": {"bhk": bhk}})
            try:
                response = es.search(
                    index=self.settings.elastic_index_rentals,
                    size=8,
                    query={"bool": {"filter": filters}},
                    sort=[{"rent": {"order": "asc"}}],
                )
                hits = [hit["_source"] for hit in response["hits"]["hits"]]
                if hits:
                    return hits
            except Exception as exc:
                self._last_error = str(exc)

        return [
            rental
            for rental in SAMPLE_RENTALS
            if (not area or rental["area"] == area) and (not bhk or rental["bhk"] == bhk)
        ][:8]

    def get_area_benchmark(self, area: Optional[str], bhk: Optional[int] = None) -> Dict:
        es = self.client
        if es and area:
            try:
                response = es.search(
                    index=self.settings.elastic_index_areas,
                    size=1,
                    query={"term": {"area": area}},
                )
                hits = response["hits"]["hits"]
                if hits:
                    return hits[0]["_source"]
            except Exception as exc:
                self._last_error = str(exc)

        if area:
            for item in AREA_INTELLIGENCE:
                if item["area"] == area:
                    return item
        return {}

    def average_from_rentals(self, area: Optional[str], bhk: Optional[int]) -> Optional[int]:
        rentals = self.search_rentals(area, bhk)
        if not rentals:
            return None
        rents = [r["rent"] for r in rentals if r.get("rent")]
        if not rents:
            return None
        return round(sum(rents) / len(rents))
