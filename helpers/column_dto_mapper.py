"""
Helpers estáticos para mapear metadatos de columnas (dict) a ColumnDTO.
"""

from typing import Any

from helpers.row_converter import RowConverter
from models.column_dto import ColumnDTO


class ColumnDtoMapper:
    """Métodos estáticos para construir ColumnDTO desde filas/dicts de metadatos."""

    @staticmethod
    def row_dict_to_column_dto(d: dict[str, Any]) -> ColumnDTO:
        """Construye un ColumnDTO a partir de un dict de metadatos de columna."""
        # ODBC: TABLE_CAT / TABLE_SCHEM | alternativas REST
        cat = RowConverter.get_value(d, "TABLE_CAT", "TABLE_CATALOG", "catalog_name")
        sch = RowConverter.get_value(d, "TABLE_SCHEM", "TABLE_SCHEMA", "schema_name")
        tbl = RowConverter.get_value(d, "TABLE_NAME", "table_name")
        col = RowConverter.get_value(d, "COLUMN_NAME", "column_name")
        # ODBC: TYPE_NAME contiene el tipo legible; DATA_TYPE es un entero numérico
        dtype = RowConverter.get_value(d, "TYPE_NAME", "DATA_TYPE", "data_type")
        pos = RowConverter.safe_int(RowConverter.get_value(d, "ORDINAL_POSITION"))
        return ColumnDTO(
            catalog_name=cat or None,
            schema_name=sch or None,
            table_name=tbl or None,
            column_name=col or None,
            data_type=dtype or None,
            ordinal_position=pos,
        )
