"""
Helpers estáticos para convertir filas del conector Databricks (Row/tupla) a dict
y para obtener valores de dicts con claves normalizadas (case-insensitive).
"""

from typing import Any, Optional


class RowConverter:
    """Métodos estáticos para convertir filas del conector y leer dicts con claves flexibles."""

    @staticmethod
    def _from_as_dict(row: Any) -> Optional[dict[str, Any]]:
        """Si row tiene asDict() y devuelve dict, lo devuelve; si no, None."""
        if not hasattr(row, "asDict"):
            return None
        d = row.asDict()
        return dict((d or {}).items()) if isinstance(d, dict) else None

    @staticmethod
    def _from_fields_or_columns(row: Any, columns: Optional[list[str]]) -> Optional[dict[str, Any]]:
        """Si row tiene __fields__/iterable o columns, devuelve dict; si no, None."""
        if hasattr(row, "__fields__") and hasattr(row, "__iter__"):
            keys = list(row.__fields__) if row.__fields__ else (columns or [])
            keys = keys or columns or []
            if keys:
                return dict(zip(keys, row))
        if columns and hasattr(row, "__iter__"):
            return dict(zip(columns, row))
        return None

    @staticmethod
    def row_to_dict(
        row: Any,
        columns: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        """
        Convierte una fila (Row o tupla) del conector en un dict.
        Si columns se pasa, se usa ese orden cuando la fila es por posición.

        Args:
            row: Fila devuelta por cursor.fetchall() (Row o tupla).
            columns: Nombres de columnas opcionales para filas por posición.

        Returns:
            Diccionario clave -> valor. Vacío si row es None o no convertible.
        """
        if row is None:
            return {}
        result = RowConverter._from_as_dict(row)
        if result is not None:
            return result
        result = RowConverter._from_fields_or_columns(row, columns)
        return result if result is not None else {}

    @staticmethod
    def norm_key(key: str) -> str:
        """Normaliza nombre de columna a minúsculas para comparación."""
        return (key or "").strip().lower()

    @staticmethod
    def get_value(d: dict[str, Any], *keys: str) -> Any:
        """
        Obtiene el primer valor presente en d para las claves dadas (case-insensitive).

        Args:
            d: Diccionario de donde leer.
            *keys: Nombres de clave a probar (ej. 'TABLE_CATALOG', 'catalog_name').

        Returns:
            El valor de la primera clave que exista, o None.
        """
        d_lower = {RowConverter.norm_key(k): v for k, v in d.items()}
        for k in keys:
            v = d_lower.get(RowConverter.norm_key(k))
            if v is not None:
                return v
        return None

    @staticmethod
    def safe_int(value: Any) -> Optional[int]:
        """
        Convierte un valor a int o devuelve None (para ORDINAL_POSITION, etc.).
        Acepta None, int, o valores convertibles a int.
        """
        if value is None:
            return None
        if isinstance(value, int):
            return value
        try:
            return int(value)
        except (TypeError, ValueError):
            return None
