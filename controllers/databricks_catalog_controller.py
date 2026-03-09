"""
Controlador para listar catálogos, esquemas, tablas y columnas de Databricks
(Unity Catalog) mediante el MCP.
"""

from __future__ import annotations

from typing import Optional

from fastmcp import Context

from core.mvc.base_controller import BaseController
from models.catalog_dto import CatalogDTO
from models.column_dto import ColumnDTO
from models.schema_dto import SchemaDTO
from models.table_dto import TableDTO
from models.view_definition_dto import ViewDefinitionDTO
from services.databricks_catalog_service import DatabricksCatalogService


class DatabricksCatalogController(BaseController):
    TAG: str = "Databricks catalog controller"

    def register_routes(self) -> None:
        self.add_tool(
            name="list_databricks_catalogs",
            description=(
                "Lista los catálogos de Databricks (Unity Catalog) visibles para la conexión configurada. "
                "Cada elemento incluye el nombre del catálogo. Útil para explorar el metastore."
            ),
            endpoint=self.list_catalogs,
        )
        self.add_tool(
            name="list_databricks_schemas",
            description=(
                "Lista los esquemas de Databricks, opcionalmente filtrados por catálogo y/o nombre de esquema. "
                "Cada elemento incluye catalog_name y schema_name."
            ),
            endpoint=self.list_schemas,
        )
        self.add_tool(
            name="list_databricks_tables",
            description=(
                "Lista las tablas y vistas de Databricks, con filtros opcionales por catálogo, esquema, nombre de tabla y tipo. "
                "Cada elemento incluye catalog_name, schema_name, table_name, table_type y full_name (catalog.schema.table)."
            ),
            endpoint=self.list_tables,
        )
        self.add_tool(
            name="list_databricks_columns",
            description=(
                "Lista las columnas de las tablas de Databricks, con filtros opcionales. "
                "Cada elemento incluye catalog_name, schema_name, table_name, column_name, data_type y ordinal_position."
            ),
            endpoint=self.list_columns,
        )
        self.add_tool(
            name="get_databricks_view_definitions",
            description=(
                "Devuelve las definiciones SQL de las vistas de un catálogo de Databricks, consultando "
                "INFORMATION_SCHEMA.VIEWS. Cada elemento incluye catalog_name, schema_name, view_name y "
                "view_definition (el SELECT completo con las tablas y vistas que usa). "
                "Útil para entender de qué tablas se nutre una vista o depurar su lógica. "
                "catalog_name es obligatorio; schema_name y view_name son filtros opcionales."
            ),
            endpoint=self.get_view_definitions,
        )

    async def list_catalogs(self, ctx: Context) -> list[CatalogDTO]:
        try:
            service = self.container.get_service(DatabricksCatalogService)
            return await service.list_catalogs()
        except Exception as e:
            await ctx.error(
                f"Error al listar catálogos: {e}",
                logger_name=self.logger.name,
            )
            raise

    async def list_schemas(
        self,
        ctx: Context,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
    ) -> list[SchemaDTO]:
        try:
            service = self.container.get_service(DatabricksCatalogService)
            return await service.list_schemas(
                catalog_name=catalog_name,
                schema_name=schema_name,
            )
        except Exception as e:
            await ctx.error(
                f"Error al listar esquemas: {e}",
                logger_name=self.logger.name,
            )
            raise

    async def list_tables(
        self,
        ctx: Context,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
        table_name: Optional[str] = None,
        table_types: Optional[list[str]] = None,
    ) -> list[TableDTO]:
        try:
            service = self.container.get_service(DatabricksCatalogService)
            return await service.list_tables(
                catalog_name=catalog_name,
                schema_name=schema_name,
                table_name=table_name,
                table_types=table_types,
            )
        except Exception as e:
            await ctx.error(
                f"Error al listar tablas: {e}",
                logger_name=self.logger.name,
            )
            raise

    async def list_columns(
        self,
        ctx: Context,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
        table_name: Optional[str] = None,
        column_name: Optional[str] = None,
    ) -> list[ColumnDTO]:
        try:
            service = self.container.get_service(DatabricksCatalogService)
            return await service.list_columns(
                catalog_name=catalog_name,
                schema_name=schema_name,
                table_name=table_name,
                column_name=column_name,
            )
        except Exception as e:
            await ctx.error(
                f"Error al listar columnas: {e}",
                logger_name=self.logger.name,
            )
            raise

    async def get_view_definitions(
        self,
        ctx: Context,
        catalog_name: str,
        schema_name: Optional[str] = None,
        view_name: Optional[str] = None,
    ) -> list[ViewDefinitionDTO]:
        try:
            service = self.container.get_service(DatabricksCatalogService)
            return await service.get_view_definitions(
                catalog_name=catalog_name,
                schema_name=schema_name,
                view_name=view_name,
            )
        except Exception as e:
            await ctx.error(
                f"Error al obtener definiciones de vistas: {e}",
                logger_name=self.logger.name,
            )
            raise
