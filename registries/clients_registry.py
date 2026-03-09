from core.registry.base_service_registry import BaseServiceRegistry, register_service
from core.di.dependency_injector import DependencyContainer
from core.config.configuration import Configuration
from clients.azure_credential_manager import AzureCredentialManager
from clients.databricks_query_client import DatabricksQueryClient
from clients.databricks_catalog_client import DatabricksCatalogClient


class ClientsRegistry(BaseServiceRegistry):
    def __init__(self, container: DependencyContainer):
        self.container = container
        super().__init__()

    @register_service
    def register_clients(self):
        self.container.add_singleton(Configuration, lambda: Configuration())

        self.container.add_scoped(
            AzureCredentialManager,
            lambda: AzureCredentialManager(
                create_sync=True, create_async=True, token_refresh_buffer=300
            ),
        )

        self.container.add_scoped(
            DatabricksQueryClient,
            lambda: DatabricksQueryClient(
                config=self.container.get_service(Configuration),
                credential_manager=self.container.get_service(AzureCredentialManager),
            ),
        )

        self.container.add_scoped(
            DatabricksCatalogClient,
            lambda: DatabricksCatalogClient(
                config=self.container.get_service(Configuration),
                credential_manager=self.container.get_service(AzureCredentialManager),
            ),
        )
