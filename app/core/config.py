import os

from dotenv import load_dotenv
from pydantic import BaseConfig

load_dotenv()


class GlobalConfig(BaseConfig):
    title: str = os.environ.get("TITLE")
    version: str = "1.0.0"
    description: str = os.environ.get("DESCRIPTION")
    openapi_prefix: str = os.environ.get("OPENAPI_PREFIX")
    docs_url: str = "/docs"
    redoc_url: str = "/redoc"
    openapi_url: str = "/openapi.json"
    api_prefix: str = "/api"
    debug: bool = os.environ.get("DEBUG")

    grpc_bakery: str = os.environ.get("GRPC_BAKERY", "bakery:50051")
    grpc_bar: str = os.environ.get("GRPC_BAR", "bar:50052")
    grpc_kitchen: str = os.environ.get("GRPC_KITCHEN", "kitchen:50053")


settings = GlobalConfig()
