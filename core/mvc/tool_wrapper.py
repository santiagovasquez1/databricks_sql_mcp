from typing import Callable, Any, TYPE_CHECKING

from core.mvc.tool_decorator import ToolDecorator

if TYPE_CHECKING:
    from core.mvc.scoped_mcp import ScopedMCP


class ToolWrapper:
    """
    Interceptor de un método registrador de FastMCP (tool, prompt, resource, etc.).

    Cuando el controlador llama a `self.mcp.tool(name="...", description="...")`,
    `ScopedMCP.__getattr__` devuelve una instancia de `ToolWrapper` en lugar del
    método original. Al invocar el wrapper con esos argumentos, se capturan y se
    devuelve un `ToolDecorator` que aplicará el scope antes de registrar la función.

    Flujo completo:
      self.mcp.tool(...)           → ToolWrapper.__call__(...)  → ToolDecorator
      @self.mcp.tool(...)          → (misma cadena)
      ToolDecorator(handler)       → handler envuelto con scope + registrado en FastMCP
    """

    def __init__(
        self,
        mcp_wrapper: "ScopedMCP",
        original_registrar: Callable[..., Any],
    ) -> None:
        self._mcp_wrapper = mcp_wrapper
        # Referencia al método original de FastMCP (e.g. FastMCP.tool, FastMCP.prompt)
        self._original_registrar = original_registrar

    def __call__(self, *args: Any, **kwargs: Any) -> ToolDecorator:
        """
        Captura los argumentos del registrador y devuelve un `ToolDecorator`.

        Args:
            *args:   Argumentos posicionales del registrador (e.g. URI en resource).
            **kwargs: Argumentos clave del registrador (name, description, tags, etc.).

        Returns:
            ToolDecorator que aplicará el scope y registrará la función en FastMCP.
        """
        return ToolDecorator(self._mcp_wrapper, self._original_registrar, args, kwargs)
