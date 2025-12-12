from dataclasses import dataclass
from pymongo import MongoClient
from pymongo.collection import Collection
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    MONGO_URI: str = "mongodb://localhost:27017"
    MASTER_DB_NAME: str = "org_management_master"


settings = Settings()


@dataclass(frozen=True)
class Collections:
    organizations: str = "organizations"
    admins: str = "admins"


_client: MongoClient | None = None


def get_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(settings.MONGO_URI)
    return _client


def get_master_db():
    client = get_client()
    return client[settings.MASTER_DB_NAME]


def org_collection_name(organization_name: str) -> str:
    """
    Enforces safe dynamic name
    """ ##indincation
    norm = organization_name.strip().lower().replace(" ", "_")
    norm = "".join(ch for ch in norm if ch.isalnum() or ch == "_")
    return f"org_{norm}"


def get_org_collection(collection_name: str) -> Collection:
    db = get_master_db()
    return db[collection_name]
