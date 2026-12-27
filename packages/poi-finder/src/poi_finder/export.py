"""CSV export of filtered POI results."""

import csv
from pathlib import Path

from poi_core import PoiRecord

COLUMNS = ("name", "category", "x", "y", "z")


def write_csv(records: list[PoiRecord], path: Path) -> Path:
    """Write the visible filtered rows to a CSV file; refuse empty exports."""
    if not records:
        raise ValueError("Nothing to export")
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        for record in records:
            writer.writerow([record.name, record.category, record.x, record.y, record.z])
    return path
