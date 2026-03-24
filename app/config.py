from __future__ import annotations

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "TruthLens - Truth Consistency Engine"
    app_version: str = "1.0.0"
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000


settings = Settings()
