"""
Servicio para listar catálogos, esquemas, tablas y columnas de Databricks
de forma estructurada y amigable para el MCP. Usa Context de FastMCP para logging.
"""

import asyncio
import logging
from typing import Optional

from fastmcp import Context

from clients.databricks_catalog_client import DatabricksCatalogClient
from helpers.column_dto_mapper import ColumnDtoMapper
from helpers.row_converter import RowConverter
from models.catalog_dto import CatalogDTO
from models.column_dto import ColumnDTO
from models.schema_dto import SchemaDTO
from models.table_dto import TableDTO
from models.view_definition_dto import ViewDefinitionDTO


class DatabricksCatalogService:
    """
    Expone catálogos, esquemas, tablas y columnas a los que la conexión tiene acceso,
    devolviendo DTOs listos para mostrar en el MCP.
    """

    def __init__(
        self,
        catalog_client: DatabricksCatalogClient,
        context: Context,
    ) -> None:
        self._client = catalog_client
        self._context = context
        self._logger = logging.getLogger(__name__)

    async def list_catalogs(self) -> list[CatalogDTO]:
        """
        Lista los catálogos visibles para la conexión.

        Returns:
            Lista de CatalogDTO con nombre del catálogo.
        """
        try:
            await self._context.info(
                "Listando catálogos de Databricks",
                logger_name=self._logger.name,
            )
            raw = await asyncio.to_thread(self._client.list_catalogs)
            raw_list = raw or []
            result: list[CatalogDTO] = []
            for row in raw_list:
                d = RowConverter.row_to_dict(row)
                # ODBC: TABLE_CAT | Unity Catalog REST: TABLE_CATALOG, catalog_name
                name = RowConverter.get_value(d, "TABLE_CAT", "TABLE_CATALOG", "name", "catalog_name") or None
                result.append(CatalogDTO(name=name))
            await self._context.info(
                f"Catálogos obtenidos: {len(result)}",
                logger_name=self._logger.name,
            )
            return result
        except Exception as e:
            await self._context.error(
                f"Error al listar catálogos: {e}",
                logger_name=self._logger.name,
            )
            raise

    async def list_schemas(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
    ) -> list[SchemaDTO]:
        """
        Lista los esquemas, opcionalmente filtrados por catálogo y/o nombre de esquema.

        Returns:
            Lista de SchemaDTO con catalog_name y schema_name.
        """
        try:
            await self._context.info(
                f"Listando esquemas (catalog={catalog_name!r}, schema={schema_name!r})",
                logger_name=self._logger.name,
            )
            raw = await asyncio.to_thread(
                self._client.list_schemas,
                catalog_name,
                schema_name,
            )
            result: list[SchemaDTO] = []
            for row in raw or []:
                d = RowConverter.row_to_dict(row)
                # ODBC: TABLE_CAT / TABLE_SCHEM | alternativas REST
                cat = RowConverter.get_value(d, "TABLE_CAT", "TABLE_CATALOG", "catalog_name") or None
                sch = RowConverter.get_value(d, "TABLE_SCHEM", "TABLE_SCHEMA", "schema_name") or None
                result.append(SchemaDTO(catalog_name=cat, schema_name=sch))
            await self._context.info(
                f"Esquemas obtenidos: {len(result)}",
                logger_name=self._logger.name,
            )
            return result
        except Exception as e:
            await self._context.error(
                f"Error al listar esquemas: {e}",
                logger_name=self._logger.name,
            )
            raise

    async def list_tables(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
        table_name: Optional[str] = None,
        table_types: Optional[list[str]] = None,
    ) -> list[TableDTO]:
        """
        Lista las tablas (y vistas) visibles, con filtros opcionales.

        Returns:
            Lista de TableDTO con catalog_name, schema_name, table_name, table_type y full_name.
        """
        try:
            await self._context.info(
                f"Listando tablas (catalog={catalog_name!r}, schema={schema_name!r}, table={table_name!r})",
                logger_name=self._logger.name,
            )
            raw = await asyncio.to_thread(
                self._client.list_tables,
                catalog_name,
                schema_name,
                table_name,
                table_types,
            )
            result: list[TableDTO] = []
            for row in raw or []:
                d = RowConverter.row_to_dict(row)
                # ODBC: TABLE_CAT / TABLE_SCHEM | alternativas REST
                cat = RowConverter.get_value(d, "TABLE_CAT", "TABLE_CATALOG", "catalog_name") or None
                sch = RowConverter.get_value(d, "TABLE_SCHEM", "TABLE_SCHEMA", "schema_name") or None
                tbl = RowConverter.get_value(d, "TABLE_NAME", "table_name") or None
                ttype = RowConverter.get_value(d, "TABLE_TYPE", "table_type") or None
                parts = [p for p in (cat, sch, tbl) if p]
                result.append(
                    TableDTO(
                        catalog_name=cat,
                        schema_name=sch,
                        table_name=tbl,
                        table_type=ttype,
                        full_name=".".join(parts) if parts else None,
                    )
                )
            await self._context.info(
                f"Tablas obtenidas: {len(result)}",
                logger_name=self._logger.name,
            )
            return result
        except Exception as e:
            await self._context.error(
                f"Error al listar tablas: {e}",
                logger_name=self._logger.name,
            )
            raise

    async def list_columns(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
        table_name: Optional[str] = None,
        column_name: Optional[str] = None,
    ) -> list[ColumnDTO]:
        """
        Lista las columnas de las tablas visibles, con filtros opcionales.

        Returns:
            Lista de ColumnDTO con catalog_name, schema_name, table_name, column_name, data_type, ordinal_position.
        """
        try:
            await self._context.info(
                f"Listando columnas (catalog={catalog_name!r}, schema={schema_name!r}, table={table_name!r})",
                logger_name=self._logger.name,
            )
            raw = await asyncio.to_thread(
                self._client.list_columns,
                catalog_name,
                schema_name,
                table_name,
                column_name,
            )
            result = [
                ColumnDtoMapper.row_dict_to_column_dto(RowConverter.row_to_dict(row))
                for row in (raw or [])
            ]
            await self._context.info(
                f"Columnas obtenidas: {len(result)}",
                logger_name=self._logger.name,
            )
            return result
        except Exception as e:
            await self._context.error(
                f"Error al listar columnas: {e}",
                logger_name=self._logger.name,
            )
            raise

    async def get_view_definitions(
        self,
        catalog_name: str,
        schema_name: Optional[str] = None,
        view_name: Optional[str] = None,
    ) -> list[ViewDefinitionDTO]:
        """
        Devuelve las definiciones SQL de las vistas del catálogo indicado,
        consultando INFORMATION_SCHEMA.VIEWS.

        Args:
            catalog_name: Catálogo en el que buscar (obligatorio).
            schema_name:  Filtro opcional por esquema.
            view_name:    Filtro opcional por nombre de vista.

        Returns:
            Lista de ViewDefinitionDTO con catalog_name, schema_name, view_name
            y view_definition (el SELECT con el que fue creada la vista).
        """
        try:
            await self._context.info(
                f"Obteniendo definiciones de vistas (catalog={catalog_name!r}, "
                f"schema={schema_name!r}, view={view_name!r})",
                logger_name=self._logger.name,
            )
            raw = await asyncio.to_thread(
                self._client.get_view_definitions,
                catalog_name,
                schema_name,
                view_name,
            )
            result: list[ViewDefinitionDTO] = []
            for row in raw or []:
                d = RowConverter.row_to_dict(row)
                result.append(
                    ViewDefinitionDTO(
                        catalog_name=RowConverter.get_value(d, "TABLE_CATALOG", "table_catalog") or None,
                        schema_name=RowConverter.get_value(d, "TABLE_SCHEMA", "table_schema") or None,
                        view_name=RowConverter.get_value(d, "TABLE_NAME", "table_name") or None,
                        view_definition=RowConverter.get_value(d, "VIEW_DEFINITION", "view_definition") or None,
                    )
                )
            await self._context.info(
                f"Definiciones de vistas obtenidas: {len(result)}",
                logger_name=self._logger.name,
            )
            return result
        except Exception as e:
            await self._context.error(
                f"Error al obtener definiciones de vistas: {e}",
                logger_name=self._logger.name,
            )
            raise
