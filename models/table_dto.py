"""
DTO para una tabla o vista en Databricks (Unity Catalog).
"""

from pydantic import BaseModel, ConfigDict, Field


class TableDTO(BaseModel):
    """Representación amigable de una tabla o vista visible para la conexión."""

    model_config = ConfigDict(frozen=False)

    catalog_name: str | None = Field(
        default=None, description="Nombre del catálogo (TABLE_CATALOG)."
    )
    schema_name: str | None = Field(
        default=None, description="Nombre del esquema (TABLE_SCHEMA)."
    )
    table_name: str | None = Field(
        default=None, description="Nombre de la tabla o vista (TABLE_NAME)."
    )
    table_type: str | None = Field(
        default=None,
        description="Tipo de objeto: TABLE, VIEW, etc. (TABLE_TYPE).",
    )
    full_name: str | None = Field(
        default=None,
        description="Nombre completo en formato catalog.schema.table (derivado).",
    )

