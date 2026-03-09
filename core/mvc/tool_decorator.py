from typing import Callable, Any, Dict, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from core.mvc.scoped_mcp import ScopedMCP


class ToolDecorator:
    """
    Decorador que envuelve la función del controlador con el scope de dependencias
    antes de registrarla en el método original de FastMCP (tool, prompt, resource, etc.).

    Actúa como el eslabón final de la cadena:
      ScopedMCP.__getattr__ → ToolWrapper.__call__ → ToolDecorator.__call__(fn)
    """

    def __init__(
        self,
        mcp_wrapper: "ScopedMCP",
        original_registrar: Callable[..., Any],
        args: Tuple[Any, ...],
        kwargs: Dict[str, Any],
    ) -> None:
        self._mcp_wrapper = mcp_wrapper
        self._original_registrar = original_registrar
        # Argumentos capturados cuando se llamó al registrador (e.g. tool(name="...", description="..."))
        self._args = args
        self._kwargs = kwargs

    def __call__(self, func: Callable[..., Any]) -> Callable[..., Any]:
        """
        Envuelve `func` con el scope del controlador y lo registra en FastMCP.

        Args:
            func: Función del controlador que será envuelta con scope y registrada.

        Returns:
            Función registrada en FastMCP, ya envuelta con manejo automático de scope.
        """
        # Primero envolvemos la función con el manejo de scope del controlador
        wrapped_func = self._mcp_wrapper._controller._wrap_with_scope(func)
        # Luego registramos la función envuelta usando el registrador original de FastMCP
        return self._original_registrar(*self._args, **self._kwargs)(wrapped_func)
