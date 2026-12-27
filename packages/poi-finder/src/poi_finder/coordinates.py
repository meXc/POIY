"""Coordinate text helpers."""

from poi_core import PoiRecord


def format_number(value: float) -> str:
    """Round to 2 decimals, trimming trailing zeros (3177.0 -> '3177')."""
    return f"{round(value, 2):.2f}".rstrip("0").rstrip(".")


def format_coord(record: PoiRecord) -> str:
    """Clipboard-ready x,y,z text for the in-game teleport console command."""
    return ",".join(format_number(v) for v in (record.x, record.y, record.z))
