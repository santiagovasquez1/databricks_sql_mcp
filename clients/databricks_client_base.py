"""
Clase base para clientes de Databricks SQL.

Centraliza la obtención de token y la creación de conexión al warehouse,
para que cada cliente (queries, catálogos) solo implemente su responsabilidad.
"""

import logging
from databricks import sql
from core.config.configuration import Configuration
from clients.azure_credential_manager import AzureCredentialManager


class DatabricksClientBase:
    """Base para clientes que usan la conexión SQL a Databricks (token + warehouse)."""

    def __init__(self, config: Configuration, credential_manager: AzureCredentialManager):
        self.server_hostname = config["DATABRICKS_SERVER_HOSTNAME"]
        self.warehouse_id = config["DATABRICKS_WHAREHOUSE_ID"]
        self._credential_manager = credential_manager
        self._scope = config.get("DATABRICKS_SCOPE") 

    def _get_valid_token(self) -> str:
        """Obtiene un token válido. Si ha expirado, genera uno nuevo."""
        return self._credential_manager.get_token(self._scope).token

    async def _get_valid_token_async(self) -> str:
        """Obtiene un token válido de forma asíncrona."""
        return (await self._credential_manager.get_token_async(self._scope)).token

    def _get_sql_connection(self):
        """Obtiene una conexión a Databricks SQL con un token válido."""
        try:
            access_token = self._get_valid_token()
            return sql.connect(
                server_hostname=self.server_hostname,
                http_path=f"/sql/1.0/warehouses/{self.warehouse_id}",
                access_token=access_token,
            )
        except Exception as e:
            logging.error(f"Error al obtener la conexión SQL: {e}")
            raise e
