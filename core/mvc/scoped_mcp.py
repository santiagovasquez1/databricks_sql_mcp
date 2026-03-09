from typing import Callable, Any, Dict, TYPE_CHECKING

from fastmcp import FastMCP
from core.mvc.tool_wrapper import ToolWrapper

if TYPE_CHECKING:
    from core.mvc.base_controller import BaseController


class ScopedMCP:
    """
    Envoltorio de `FastMCP` que intercepta los métodos registradores de herramientas
    (tool, prompt, resource, resource_template) y aplica automáticamente el manejo
    de scope de dependencias a cada función registrada.

    Esto permite que los controladores usen `self.mcp.tool(...)` de forma natural
    (tanto en estilo decorador como programático) sin necesidad de gestionar el scope
    manualmente en cada método.

    Uso en estilo decorador:
        @self.mcp.tool(name="mi_tool", description="...")
        async def mi_handler(param: str) -> str: ...

    Uso programático (vía add_tool del BaseController):
        self.mcp.tool(name="mi_tool", description="...")(self.mi_handler)
    """

    # Métodos de FastMCP que actúan como registradores de herramientas MCP.
    # Solo estos serán interceptados; el resto se delega directamente a FastMCP.
    _REGISTRAR_METHODS: frozenset[str] = frozenset(
        {"tool", "prompt", "resource", "resource_template"}
    )

    def __init__(self, mcp: FastMCP, controller: "BaseController") -> None:
        self._mcp: FastMCP = mcp
        self._controller: "BaseController" = controller
        # Caché de ToolWrappers ya creados para evitar instanciarlos en cada acceso
        self._cached_wrappers: Dict[str, ToolWrapper] = {}

    def __getattr__(self, name: str) -> Any:
        """
        Intercepta el acceso a atributos de FastMCP.

        Si el atributo es un método registrador conocido (tool, prompt, resource,
        resource_template), devuelve un `ToolWrapper` que inyectará el manejo de
        scope antes de registrar la función. Para cualquier otro atributo, delega
        directamente a la instancia de FastMCP subyacente.

        Args:
            name: Nombre del atributo solicitado.

        Returns:
            `ToolWrapper` para métodos registradores, o el atributo original de FastMCP.
        """
        # Devolver desde caché si ya se creó el wrapper para este método
        if name in self._cached_wrappers:
            return self._cached_wrappers[name]

        attr: Any = getattr(self._mcp, name)

        # Solo interceptamos métodos registradores conocidos y que sean invocables
        if name in self._REGISTRAR_METHODS and callable(attr):
            wrapper = ToolWrapper(self, attr)
            self._cached_wrappers[name] = wrapper
            return wrapper

        # Para cualquier otro atributo (run, run_async, mount, etc.) delegamos directamente
        return attr

    def __setattr__(self, name: str, value: Any) -> None:
        """
        Gestiona la asignación de atributos.

        Los atributos privados (prefijo `_`) se almacenan localmente en esta instancia;
        los públicos se delegan al FastMCP subyacente.

        Args:
            name:  Nombre del atributo a asignar.
            value: Valor a asignar.
        """
        if name.startswith("_"):
            super().__setattr__(name, value)
        else:
            setattr(self._mcp, name, value)
