"""
Configuración del MCP.

Resuelve variables desde os.environ (que incluye el bloque "env" de mcp.json
cuando Cursor/VS Code inicia el servidor, o .env en desarrollo local).
Soporta alias de claves para mayor flexibilidad.
"""

import os
from typing import Any, Optional

# Mapeo: clave canónica -> alias aceptados (para resolución alternativa)
_KEY_ALIASES: dict[str, list[str]] = {
    "AZURE_SUBSCRIPTION_ID": ["SUBSCRIPTION_ID", "SUB_ID"],
    "MS_GRAPH_BASE_URL": ["GRAPH_BASE_URL", "GRAPH_URL"],
    "AZURE_DEVOPS_PAT": ["ADO_PAT", "DEVOPS_PAT", "PAT"],
}


def _resolve_key(key: str, env: dict) -> Optional[str]:
    """Búsqueda case-insensitive en env."""
    key_lower = key.lower()
    for k, v in env.items():
        if k and v is not None and k.lower() == key_lower:
            return v
    return None


class Configuration(dict):
    """
    Configuración case-insensitive desde variables de entorno.

    En Cursor/VS Code, el bloque "env" de mcp.json se inyecta al proceso:
    {
      "mcpServers": {
        "AzureMcp": {
          "command": "python",
          "args": ["main.py"],
          "env": {
            "AZURE_SUBSCRIPTION_ID": "xxx",
            "AZURE_TENANT_ID": "xxx",
            ...
          }
        }
      }
    }
    """

    def __init__(self, env: Optional[dict] = None):
        source = dict(os.environ) if env is None else {**dict(os.environ), **env}
        super().__init__(source)

    def __getitem__(self, key: str) -> Optional[Any]:
        value = _resolve_key(key, self)
        if value is not None:
            return value
        # Intentar alias para claves conocidas
        aliases = _KEY_ALIASES.get(key.upper(), [])
        for alias in aliases:
            value = _resolve_key(alias, self)
            if value is not None:
                return value
        return None

    def get(self, key: str, default: Any = None) -> Any:
        value = self[key]
        return default if value is None else value
