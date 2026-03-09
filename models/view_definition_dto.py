"""
DTO para la definición SQL de una vista en Databricks (Unity Catalog).
"""

from pydantic import BaseModel, ConfigDict, Field


class ViewDefinitionDTO(BaseModel):
    """
    Definición de una vista: coordenadas (catalog, schema, name) más el SQL
    con el que fue creada (VIEW_DEFINITION de INFORMATION_SCHEMA.VIEWS).
    """

    model_config = ConfigDict(frozen=False)

    catalog_name: str | None = Field(
        default=None, description="Catálogo al que pertenece la vista."
    )
    schema_name: str | None = Field(
        default=None, description="Esquema al que pertenece la vista."
    )
    view_name: str | None = Field(
        default=None, description="Nombre de la vista."
    )
    view_definition: str | None = Field(
        default=None,
        description=(
            "Sentencia SQL que define la vista (contenido de VIEW_DEFINITION "
            "en INFORMATION_SCHEMA.VIEWS). Incluye el SELECT completo con las "
            "tablas/vistas referenciadas."
        ),
    )
