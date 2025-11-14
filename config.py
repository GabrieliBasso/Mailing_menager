from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    # ajuste aqui se você quiser mudar o banco depois
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@localhost:5432/postgres"
    )

    # limites para preview/export
    MAX_PREVIEW_ROWS: int = int(os.getenv("MAX_PREVIEW_ROWS", "200"))
    MAX_EXPORT_ROWS: int = int(os.getenv("MAX_EXPORT_ROWS", "200000"))

settings = Settings()
