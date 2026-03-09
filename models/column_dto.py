"""
DTO para una columna de una tabla en Databricks.
"""

from pydantic import BaseModel, ConfigDict, Field


class ColumnDTO(BaseModel):
    """Representación amigable de una columna de metadatos."""

    model_config = ConfigDict(frozen=False)

    catalog_name: str | None = Field(
        default=None, description="Nombre del catálogo (TABLE_CATALOG)."
    )
    schema_name: str | None = Field(
        default=None, description="Nombre del esquema (TABLE_SCHEMA)."
    )
    table_name: str | None = Field(
        default=None, description="Nombre de la tabla (TABLE_NAME)."
    )
    column_name: str | None = Field(
        default=None, description="Nombre de la columna (COLUMN_NAME)."
    )
    data_type: str | None = Field(
        default=None, description="Tipo de dato SQL (DATA_TYPE / TYPE_NAME)."
    )
    ordinal_position: int | None = Field(
        default=None, description="Posición ordinal de la columna (ORDINAL_POSITION)."
    )

