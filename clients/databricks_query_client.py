import asyncio
import logging
import random
import time
from typing import Any, List, Optional

from .databricks_client_base import DatabricksClientBase
from core.config.configuration import Configuration
from clients.azure_credential_manager import AzureCredentialManager

# Errores de concurrencia de Delta Lake que son transitorios y vale la pena reintentar.
_DELTA_RETRYABLE_ERRORS = (
    "DELTA_CONCURRENT_APPEND",
    "DELTA_CONCURRENT_DELETE_DELETE",
    "DELTA_CONCURRENT_DELETE_READ",
    "DELTA_CONCURRENT_TRANSACTION",
    "ConcurrentAppendException",
    "ConcurrentDeleteDeleteException",
    "ConcurrentDeleteReadException",
    "ConcurrentTransactionException",
)

_DML_MAX_RETRIES = 5
_DML_BASE_DELAY_S = 1.0   # espera base en segundos
_DML_MAX_DELAY_S = 30.0   # tope máximo de espera


def _is_delta_concurrency_error(exc: Exception) -> bool:
    """Devuelve True si la excepción corresponde a un error de concurrencia Delta transitorio."""
    msg = str(exc)
    return any(tag in msg for tag in _DELTA_RETRYABLE_ERRORS)


class DatabricksQueryClient(DatabricksClientBase):
    """
    Cliente para ejecutar consultas SQL (SELECT) y DML (UPDATE, INSERT, DELETE, MERGE)
    en el warehouse de Databricks.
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
        (tuplas/Row). Lanza si la sentencia no produce result set (ej. DML).
        """
        with self._get_sql_connection() as connection:
            try:
                cursor = connection.cursor()
                cursor.execute(query, parameters)
                if cursor.description is None:
                    raise ValueError(
                        "execute_select espera una consulta SELECT con result set. "
                        "Para UPDATE/INSERT/DELETE use execute_dml."
                    )
                return cursor.fetchall()
            except Exception as e:
                logging.error(f"Error al ejecutar la consulta SELECT: {e}")
                raise e

    def execute_dml(
        self,
        query: str,
        parameters: Optional[List[Any]] = None,
        max_retries: int = _DML_MAX_RETRIES,
    ) -> None:
        """
        Ejecuta una sentencia DML (UPDATE, INSERT, DELETE, MERGE) con reintentos
        automáticos ante errores de concurrencia de Delta Lake.

        Delta puede lanzar ConcurrentAppendException u otros errores transitorios
        cuando varias escrituras compiten sobre la misma tabla. Se reintenta con
        backoff exponencial + jitter hasta max_retries veces antes de propagar
        el error.

        No devuelve filas. Para lecturas usa execute_select.
        """
        attempt = 0
        while True:
            with self._get_sql_connection() as connection:
                try:
                    cursor = connection.cursor()
                    cursor.execute(query, parameters)
                    return
                except Exception as e:
                    if _is_delta_concurrency_error(e) and attempt < max_retries:
                        delay = min(
                            _DML_BASE_DELAY_S * (2 ** attempt) + random.uniform(0, 1),
                            _DML_MAX_DELAY_S,
                        )
                        attempt += 1
                        logging.warning(
                            "DML concurrency conflict (Delta), reintento %d/%d en %.1fs: %s",
                            attempt,
                            max_retries,
                            delay,
                            e,
                        )
                        time.sleep(delay)
                    else:
                        logging.error("Error al ejecutar la sentencia DML: %s", e)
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

    async def execute_dml_async(
        self, query: str, parameters: Optional[List[Any]] = None
    ) -> None:
        """Ejecuta una sentencia DML de manera asíncrona (UPDATE, INSERT, DELETE, MERGE)."""
        loop = asyncio.get_running_loop()
        try:
            return await loop.run_in_executor(
                None, self.execute_dml, query, parameters
            )
        except Exception as e:
            logging.error(f"Error al ejecutar la sentencia DML: {e}")
            raise e
