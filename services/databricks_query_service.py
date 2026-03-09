"""
Servicio para ejecutar consultas SELECT y DML en Databricks,
devolviendo resultados estructurados y amigables para el MCP. Usa Context de FastMCP para logging.
"""

import asyncio
import logging
from typing import Any, Optional

from fastmcp import Context

from clients.databricks_query_client import DatabricksQueryClient
from helpers.row_converter import RowConverter
from models.query_result_dto import QueryResultDTO


class DatabricksQueryService:
    """
    Expone la ejecución de SELECT (con resultado estructurado) y DML (UPDATE, INSERT, DELETE, MERGE)
    para usarlos desde el MCP de forma amigable.
    """

    def __init__(
        self,
        query_client: DatabricksQueryClient,
        context: Context,
    ) -> None:
        self._client = query_client
        self._context = context
        self._logger = logging.getLogger(__name__)

    async def execute_select(
        self,
        query: str,
        parameters: Optional[list[Any]] = None,
    ) -> QueryResultDTO:
        """
        Ejecuta una consulta SELECT y devuelve columnas y filas en formato amigable.

        Args:
            query: Sentencia SELECT.
            parameters: Parámetros opcionales (lista o dict según el conector).

        Returns:
            QueryResultDTO con columns, rows (lista de dicts) y row_count.
        """
        try:
            await self._context.info(
                "Ejecutando consulta SELECT",
                logger_name=self._logger.name,
            )
            raw_rows = await asyncio.to_thread(
                self._client.execute_select,
                query,
                parameters,
            )
            if not raw_rows:
                await self._context.info(
                    "SELECT devolvió 0 filas",
                    logger_name=self._logger.name,
                )
                return QueryResultDTO(columns=[], rows=[], row_count=0)

            columns: list[str] = []
            if hasattr(raw_rows[0], "__fields__") and getattr(
                raw_rows[0], "__fields__", None
            ):
                columns = list(raw_rows[0].__fields__)

            rows = [RowConverter.row_to_dict(r, columns) for r in raw_rows]
            await self._context.info(
                f"SELECT completado: {len(rows)} filas, {len(columns)} columnas",
                logger_name=self._logger.name,
            )
            return QueryResultDTO(
                columns=columns,
                rows=rows,
                row_count=len(rows),
            )
        except Exception as e:
            await self._context.error(
                f"Error al ejecutar SELECT: {e}",
                logger_name=self._logger.name,
            )
            raise

    async def execute_dml(
        self,
        query: str,
        parameters: Optional[list[Any]] = None,
    ) -> None:
        """
        Ejecuta una sentencia DML (UPDATE, INSERT, DELETE, MERGE).
        No devuelve filas.
        """
        try:
            await self._context.info(
                "Ejecutando sentencia DML",
                logger_name=self._logger.name,
            )
            await asyncio.to_thread(
                self._client.execute_dml,
                query,
                parameters,
            )
            await self._context.info(
                "DML ejecutado correctamente",
                logger_name=self._logger.name,
            )
        except Exception as e:
            await self._context.error(
                f"Error al ejecutar DML: {e}",
                logger_name=self._logger.name,
            )
            raise
