"""
Punto de entrada del servidor MCP de Azure.

Las variables de entorno pueden provenir de:
- mcp.json (Cursor/VS Code): bloque "env" al configurar el MCP
- .env: al ejecutar localmente (python main.py)
"""

import logging

from dotenv import load_dotenv
from fastmcp import FastMCP, Context

# Cargar .env al inicio para desarrollo local (mcp.json env tiene prioridad al usar Cursor)
load_dotenv()

from core.di.dependency_injector import DependencyContainer
from core.mvc.controller_discovery import ControllerDiscovery
from core.registry.discovery import RegistryManager

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def create_mcp_server() -> FastMCP:
    """Crea un servidor MCP."""
    logger.info("Creando servidor MCP...")
    mcp = FastMCP("Mcp azure")
    container = DependencyContainer()
    container.add_singleton(Context, lambda: Context(mcp))

    logger.info("Registrando servicios...")
    RegistryManager.create_registry(container)
    logger.info("Registrando controladores...")
    ControllerDiscovery.create(container=container, fastmcp=mcp)
    logger.info("Servidor MCP creado exitosamente")
    return mcp


mcp = create_mcp_server()


def main():
    """Punto de entrada principal para el servidor MCP."""
    mcp.run()


if __name__ == "__main__":
    main()
