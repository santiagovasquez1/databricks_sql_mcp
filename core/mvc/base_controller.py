import asyncio
import functools
import logging
from abc import ABC, abstractmethod
from typing import Callable, Any, Dict

from fastmcp import FastMCP

from core.common.disposable import IDisposable
from core.di.dependency_injector import DependencyContainer
from core.di.scope import ScopeManager
from core.mvc.scoped_mcp import ScopedMCP


class BaseController(ABC):
    def __init__(self, container: DependencyContainer, fastmcp: FastMCP) -> None:
        """
        Inicializa el controlador base con el contenedor de dependencias y el servidor FastMCP.

        El servidor FastMCP se envuelve con `ScopedMCP`, que intercepta cada registro
        de tool/prompt/resource para inyectar automáticamente el manejo de scope, de
        forma análoga a `IServiceScope` en .NET al ejecutar un método de controlador.

        El `Context` de FastMCP es por-request y NO se almacena aquí. Cada tool handler
        debe declarar `ctx: Context` como parámetro para que FastMCP lo inyecte
        automáticamente en cada invocación.

        Args:
            container: Contenedor de inyección de dependencias.
            fastmcp:   Instancia de FastMCP sobre la que se registrarán las herramientas.
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        self.container: DependencyContainer = container
        # Envuelve FastMCP con ScopedMCP para interceptar los registros de
        # tool/prompt/resource y aplicar scope automáticamente en cada invocación
        self.mcp: ScopedMCP = ScopedMCP(fastmcp, self)
        self.register_routes()

    # ------------------------------------------------------------------
    # Helpers de registro (API programática con scope automático)
    # ------------------------------------------------------------------

    def add_tool(
        self,
        *,
        name: str,
        endpoint: Callable[..., Any],
        description: str | None = None,
        tags: set[str] | None = None,
    ) -> None:
        """
        Registra una tool en FastMCP con manejo automático de scope.

        El endpoint queda envuelto con `_wrap_with_scope` antes de ser registrado,
        de modo que cada invocación de la tool crea y destruye su propio scope
        de dependencias de forma transparente.

        Args:
            name:        Nombre de la tool en el protocolo MCP.
            endpoint:    Método del controlador que implementa la tool.
            description: Descripción opcional de la tool.
            tags:        Conjunto de etiquetas para categorizar la tool.
        """
        self.mcp.tool(name=name, description=description, tags=tags)(endpoint)

    def add_prompt(
        self,
        *,
        name: str,
        endpoint: Callable[..., Any],
        description: str | None = None,
        tags: set[str] | None = None,
    ) -> None:
        """
        Registra un prompt en FastMCP con manejo automático de scope.

        Args:
            name:        Nombre del prompt en el protocolo MCP.
            endpoint:    Método del controlador que implementa el prompt.
            description: Descripción opcional del prompt.
            tags:        Conjunto de etiquetas para categorizar el prompt.
        """
        self.mcp.prompt(name=name, description=description, tags=tags)(endpoint)

    def add_resource(
        self,
        *,
        uri: str,
        endpoint: Callable[..., Any],
        name: str | None = None,
        description: str | None = None,
        tags: set[str] | None = None,
    ) -> None:
        """
        Registra un resource en FastMCP con manejo automático de scope.

        Args:
            uri:         URI que identifica el resource en el protocolo MCP.
            endpoint:    Método del controlador que implementa el resource.
            name:        Nombre opcional del resource.
            description: Descripción opcional del resource.
            tags:        Conjunto de etiquetas para categorizar el resource.
        """
        self.mcp.resource(uri, name=name, description=description, tags=tags)(endpoint)

    # ------------------------------------------------------------------
    # Método abstracto de registro
    # ------------------------------------------------------------------

    @abstractmethod
    def register_routes(self) -> None:
        """
        Método abstracto que debe implementar cada controlador para registrar
        sus tools, prompts y resources mediante `add_tool`, `add_prompt`,
        `add_resource` o directamente con `@self.mcp.tool(...)`.
        """
        pass

    # ------------------------------------------------------------------
    # Gestión de scope (equivalente a IServiceScope de .NET)
    # ------------------------------------------------------------------

    def _wrap_with_scope(self, method: Callable[..., Any]) -> Callable[..., Any]:
        """
        Envuelve un método del controlador para crear un scope de dependencias
        antes de ejecutarlo y limpiarlo al finalizar (correctamente o por excepción).

        Detecta automáticamente si el método es async o síncrono y aplica el
        wrapper apropiado, de forma análoga al comportamiento de `IServiceScope`
        en .NET cuando se ejecuta un método de controlador.

        Args:
            method: Método del controlador a envolver.

        Returns:
            Versión del método con manejo automático de scope (async o sync según corresponda).
        """
        if asyncio.iscoroutinefunction(method):
            return self._create_async_wrapper(method)
        else:
            return self._create_sync_wrapper(method)

    def _create_async_wrapper(self, method: Callable[..., Any]) -> Callable[..., Any]:
        """
        Crea un wrapper async que gestiona el scope para métodos asíncronos.

        Args:
            method: Método async del controlador a envolver.

        Returns:
            Función async envuelta con creación y destrucción automática del scope.
        """

        @functools.wraps(method)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            scope = ScopeManager.create_scope()
            ScopeManager.set_current_scope(scope)
            try:
                result = await method(*args, **kwargs)
                return result
            finally:
                await ScopeManager.dispose_scope(scope)
                ScopeManager.clear_current_scope()

        return async_wrapper

    def _create_sync_wrapper(self, method: Callable[..., Any]) -> Callable[..., Any]:
        """
        Crea un wrapper síncrono que gestiona el scope para métodos síncronos.

        Args:
            method: Método síncrono del controlador a envolver.

        Returns:
            Función síncrona envuelta con creación y destrucción automática del scope.
        """

        @functools.wraps(method)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            scope = ScopeManager.create_scope()
            ScopeManager.set_current_scope(scope)
            try:
                result = method(*args, **kwargs)
                # Si el resultado es una corrutina, el método debería ser async
                if asyncio.iscoroutine(result):
                    logging.warning(
                        f"El método '{method.__name__}' es síncrono pero retorna una corrutina. "
                        "Considera declararlo como async para un manejo correcto del scope."
                    )
                return result
            finally:
                self._dispose_scope_sync(scope)
                ScopeManager.clear_current_scope()

        return sync_wrapper

    @staticmethod
    def _dispose_scope_sync(scope: Dict[Any, Any]) -> None:
        """
        Versión síncrona del dispose del scope, utilizada por `_create_sync_wrapper`.

        Recorre todas las instancias del scope y llama a `dispose()` solo si el
        método es síncrono. Si `dispose()` es async, registra una advertencia
        porque no puede invocarse desde un contexto síncrono.

        Args:
            scope: Diccionario con las instancias de los servicios scoped activos.
        """
        for instance in scope.values():
            if isinstance(instance, IDisposable):
                if hasattr(instance, "dispose") and callable(instance.dispose):
                    if not asyncio.iscoroutinefunction(instance.dispose):
                        instance.dispose()
                    else:
                        # No se puede await desde un contexto síncrono; se advierte al desarrollador
                        logging.warning(
                            f"El servicio '{type(instance).__name__}' tiene un método dispose() "
                            "async pero se está invocando desde un contexto síncrono. "
                            "Considera usar métodos async en el controlador."
                        )
