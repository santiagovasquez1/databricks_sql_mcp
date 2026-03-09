"""
DTO para un esquema dentro de un catálogo (Databricks / Unity Catalog).
"""

from pydantic import BaseModel, ConfigDict, Field


class SchemaDTO(BaseModel):
    """Representación amigable de un esquema visible para la conexión."""

    model_config = ConfigDict(frozen=False)

    catalog_name: str | None = Field(
        default=None, description="Nombre del catálogo (TABLE_CATALOG)."
    )
    schema_name: str | None = Field(
        default=None, description="Nombre del esquema (TABLE_SCHEMA)."
    )

