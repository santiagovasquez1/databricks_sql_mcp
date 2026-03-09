"""
Controlador para ejecutar consultas SELECT en Databricks mediante el MCP.
"""

from __future__ import annotations

from typing import Any, Optional

from fastmcp import Context

from core.mvc.base_controller import BaseController
from models.query_result_dto import QueryResultDTO
from services.databricks_query_service import DatabricksQueryService


class DatabricksQueryController(BaseController):
    TAG: str = "Databricks query controller"

    def register_routes(self) -> None:
        self.add_tool(
            name="execute_databricks_select",
            description=(
                "Ejecuta una consulta SELECT en Databricks y devuelve el resultado estructurado: "
                "nombres de columnas, filas como lista de diccionarios y número de filas. "
                "Solo debe usarse para consultas de lectura (SELECT)."
            ),
            endpoint=self.execute_select,
        )

    async def execute_select(
        self,
        ctx: Context,
        query: str,
        parameters: Optional[list[Any]] = None,
    ) -> QueryResultDTO:
        try:
            service = self.container.get_service(DatabricksQueryService)
            return await service.execute_select(query=query, parameters=parameters)
        except Exception as e:
            await ctx.error(
                f"Error al ejecutar SELECT: {e}",
                logger_name=self.logger.name,
            )
            raise
