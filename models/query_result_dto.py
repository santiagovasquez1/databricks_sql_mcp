"""
DTO para el resultado de una consulta SELECT en Databricks.
"""

from pydantic import BaseModel, ConfigDict, Field


class QueryResultDTO(BaseModel):
    """
    Resultado de una consulta SELECT: nombres de columnas y filas como listas de dicts.
    Cada fila es un diccionario clave -> valor (nombre de columna -> valor).
    """

    model_config = ConfigDict(frozen=False)

    columns: list[str] = Field(
        default_factory=list,
        description="Nombres de las columnas del result set.",
    )
    rows: list[dict[str, object]] = Field(
        default_factory=list,
        description="Filas del resultado; cada una es un dict {nombre_columna: valor}.",
    )
    row_count: int = Field(
        default=0,
        description="Número de filas devueltas.",
    )

