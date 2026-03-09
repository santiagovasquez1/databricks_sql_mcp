"""
DTO para un catálogo de Unity Catalog (Databricks).
"""

from pydantic import BaseModel, ConfigDict, Field


class CatalogDTO(BaseModel):
    """Representación amigable de un catálogo visible para la conexión."""

    model_config = ConfigDict(frozen=False)

    name: str | None = Field(default=None, description="Nombre del catálogo (TABLE_CATALOG).")

