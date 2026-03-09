import asyncio
import logging
from typing import Any, List, Optional

from .databricks_client_base import DatabricksClientBase
from core.config.configuration import Configuration
from clients.azure_credential_manager import AzureCredentialManager


class DatabricksQueryClient(DatabricksClientBase):
    """
    Cliente para ejecutar consultas SQL (SELECT) en el warehouse de Databricks.
    """

    def __init__(self, config: Configuration, credential_manager: AzureCredentialManager):
        super().__init__(config, credential_manager)
        self.schema_cadenasuministros = config["DATABRICKS_SCHEMA_CADENASUMINISTROS"]
        self.schema_ariba = config["DATABRICKS_SCHEMA_ARIBA"]

    def execute_select(
        self, query: str, parameters: Optional[List[Any]] = None
    ) -> List[Any]:
        """
        Ejecuta una consulta SELECT de manera síncrona y devuelve las filas.

        Usar solo para consultas de lectura (SELECT). Devuelve lista de filas
        (tuplas/Row). Lanza si la sentencia no produce result set.
        """
        with self._get_sql_connection() as connection:
            try:
                cursor = connection.cursor()
                cursor.execute(query, parameters)
                if cursor.description is None:
                    raise ValueError(
                        "execute_select espera una consulta SELECT con result set. "
                        "Use solo consultas de lectura (SELECT)."
                    )
                return cursor.fetchall()
            except Exception as e:
                logging.error(f"Error al ejecutar la consulta SELECT: {e}")
                raise e

    async def execute_select_async(
        self, query: str, parameters: Optional[List[Any]] = None
    ) -> List[Any]:
        """Ejecuta una consulta SELECT de manera asíncrona y devuelve las filas."""
        loop = asyncio.get_running_loop()
        try:
            return await loop.run_in_executor(
                None, self.execute_select, query, parameters
            )
        except Exception as e:
            logging.error(f"Error al ejecutar la consulta SELECT: {e}")
            raise e
