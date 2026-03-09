from core.registry.base_service_registry import BaseServiceRegistry, register_service
from core.di.dependency_injector import DependencyContainer
from services.databricks_catalog_service import DatabricksCatalogService
from services.databricks_query_service import DatabricksQueryService


class ServicesRegistry(BaseServiceRegistry):
    """Registro de la capa de servicios (usan los clientes inyectados)."""

    def __init__(self, container: DependencyContainer):
        self.container = container
        super().__init__()

    @register_service
    def register_services(self):
        self.container.add_scoped(DatabricksCatalogService)
        self.container.add_scoped(DatabricksQueryService)
