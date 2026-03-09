"""
Cliente para listar catálogos, esquemas, tablas y columnas a los que la conexión tiene acceso.

Usa la misma conexión y permisos que el warehouse de Databricks (Unity Catalog).
"""

import asyncio
import logging
from typing import Any, List, Optional
from .databricks_client_base import DatabricksClientBase


class DatabricksCatalogClient(DatabricksClientBase):
    """
    Cliente para consultar metadatos del warehouse: catálogos, esquemas, tablas y columnas
    visibles según los permisos de la conexión.
    """

    def list_catalogs(self) -> List[Any]:
        """Lista los catálogos a los que la conexión tiene acceso."""
        with self._get_sql_connection() as connection:
            try:
                cursor = connection.cursor()
                cursor.catalogs()
                return cursor.fetchall()
            except Exception as e:
                logging.error(f"Error al listar catálogos: {e}")
                raise e

    def list_schemas(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
    ) -> List[Any]:
        """
        Lista los esquemas. Opcionalmente filtrados por catálogo y/o nombre de esquema.

        Los nombres pueden contener el comodín % (ej. 'mi_%').
        En entornos Unity Catalog, catalog_name suele ser obligatorio.
        """
        with self._get_sql_connection() as connection:
            try:
                cursor = connection.cursor()
                cursor.schemas(
                    catalog_name=catalog_name,
                    schema_name=schema_name,
                )
                return cursor.fetchall()
            except Exception as e:
                logging.error(f"Error al listar esquemas: {e}")
                raise e

    def list_tables(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
        table_name: Optional[str] = None,
        table_types: Optional[List[str]] = None,
    ) -> List[Any]:
        """
        Lista las tablas (y vistas) visibles. Filtros opcionales por catálogo, esquema,
        nombre de tabla y tipo (ej. ['TABLE', 'VIEW']).
        """
        with self._get_sql_connection() as connection:
            try:
                cursor = connection.cursor()
                cursor.tables(
                    catalog_name=catalog_name,
                    schema_name=schema_name,
                    table_name=table_name,
                    table_types=table_types,
                )
                return cursor.fetchall()
            except Exception as e:
                logging.error(f"Error al listar tablas: {e}")
                raise e

    def list_columns(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
        table_name: Optional[str] = None,
        column_name: Optional[str] = None,
    ) -> List[Any]:
        """
        Lista las columnas de las tablas visibles. Filtros opcionales por catálogo,
        esquema, tabla y nombre de columna (pueden usar %).
        """
        with self._get_sql_connection() as connection:
            try:
                cursor = connection.cursor()
                cursor.columns(
                    catalog_name=catalog_name,
                    schema_name=schema_name,
                    table_name=table_name,
                    column_name=column_name,
                )
                return cursor.fetchall()
            except Exception as e:
                logging.error(f"Error al listar columnas: {e}")
                raise e

    def get_view_definitions(
        self,
        catalog_name: str,
        schema_name: Optional[str] = None,
        view_name: Optional[str] = None,
    ) -> List[Any]:
        """
        Devuelve las definiciones SQL de las vistas visibles consultando
        INFORMATION_SCHEMA.VIEWS del catálogo indicado.

        Args:
            catalog_name: Catálogo en el que buscar (obligatorio; determina qué
                          INFORMATION_SCHEMA se consulta).
            schema_name:  Filtro opcional por nombre de esquema (exacto).
            view_name:    Filtro opcional por nombre de vista (exacto).

        Returns:
            Lista de filas con TABLE_CATALOG, TABLE_SCHEMA, TABLE_NAME y VIEW_DEFINITION.
        """
        filters = ["1=1"]
        if schema_name:
            filters.append(f"table_schema = '{schema_name}'")
        if view_name:
            filters.append(f"table_name = '{view_name}'")

        where_clause = " AND ".join(filters)
        query = (
            f"SELECT table_catalog, table_schema, table_name, view_definition "
            f"FROM `{catalog_name}`.information_schema.views "
            f"WHERE {where_clause} "
            f"ORDER BY table_schema, table_name"
        )

        with self._get_sql_connection() as connection:
            try:
                cursor = connection.cursor()
                cursor.execute(query)
                return cursor.fetchall()
            except Exception as e:
                logging.error(f"Error al obtener definiciones de vistas: {e}")
                raise e

    async def list_catalogs_async(self) -> List[Any]:
        """Lista los catálogos de forma asíncrona."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, self.list_catalogs)

    async def list_schemas_async(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
    ) -> List[Any]:
        """Lista los esquemas de forma asíncrona."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            None, self.list_schemas, catalog_name, schema_name
        )

    async def list_tables_async(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
        table_name: Optional[str] = None,
        table_types: Optional[List[str]] = None,
    ) -> List[Any]:
        """Lista las tablas de forma asíncrona."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            None,
            self.list_tables,
            catalog_name,
            schema_name,
            table_name,
            table_types,
        )

    async def list_columns_async(
        self,
        catalog_name: Optional[str] = None,
        schema_name: Optional[str] = None,
        table_name: Optional[str] = None,
        column_name: Optional[str] = None,
    ) -> List[Any]:
        """Lista las columnas de forma asíncrona."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            None,
            self.list_columns,
            catalog_name,
            schema_name,
            table_name,
            column_name,
        )
