"""Side map panel: renders biomes.png and markers for checked POIs."""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from poi_core import PoiRecord
from poi_core.world_map import read_heightmap_size

CANVAS_SIZE = 512
MARKER_RADIUS = 4
CATEGORY_COLORS = {"prefab": "red", "city": "blue", "spawn": "green"}
MAP_MISSING_MESSAGE = "no map available"
SIZE_MISSING_MESSAGE = "positions cannot be placed"
LEGEND_TEXT = "prefab red, city blue, spawn green"


def map_pixel(x: float, z: float, size_x: float, size_z: float, width: int, height: int) -> tuple[float, float]:
    """Full-image pixel for world (x, z); world (0,0) is the image center."""
    px = (x + size_x / 2) / size_x * width
    py = (z + size_z / 2) / size_z * height
    return (px, py)


class MapPanel(ttk.Frame):
    """Canvas showing biomes.png scaled to fit, plus markers for checked POIs."""

    def __init__(self, parent: tk.Widget):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, width=CANVAS_SIZE, height=CANVAS_SIZE, highlightthickness=0)
        self.canvas.pack()
        self.status = ttk.Label(self, text="")
        self.status.pack()
        ttk.Label(self, text=LEGEND_TEXT).pack()
        self.image = None
        self.scale = 1
        self.size: tuple[float, float] | None = None

    def set_server(self, server_dir: Path | None) -> None:
        """Load biomes.png and HeightMapSize for one server; show messages on failure."""
        self.canvas.delete("all")
        self.image = None
        self.scale = 1
        self.size = None
        if server_dir is None:
            self.status.config(text="")
            return
        self.size = read_heightmap_size(server_dir)
        image_path = server_dir / "World" / "biomes.png"
        if not image_path.is_file():
            self.status.config(text=MAP_MISSING_MESSAGE)
            return
        try:
            image = tk.PhotoImage(file=str(image_path))
        except tk.TclError:
            self.status.config(text=MAP_MISSING_MESSAGE)
            return
        self.scale = max(1, image.width() // CANVAS_SIZE)
        self.image = image.subsample(self.scale)
        self.canvas.create_image(CANVAS_SIZE // 2, CANVAS_SIZE // 2, image=self.image, tags="map")
        self.status.config(text="" if self.size else SIZE_MISSING_MESSAGE)

    def render(self, records: list[PoiRecord], checked: set[PoiRecord]) -> None:
        """Full repaint: draw markers for checked records still listed."""
        self.canvas.delete("marker")
        if self.image is None or self.size is None:
            return
        width = self.image.width() * self.scale
        height = self.image.height() * self.scale
        offset_x = (CANVAS_SIZE - self.image.width()) / 2
        offset_y = (CANVAS_SIZE - self.image.height()) / 2
        for record in records:
            if record not in checked:
                continue
            px, py = map_pixel(record.x, record.z, self.size[0], self.size[1], width, height)
            cx = offset_x + px / self.scale
            cy = offset_y + py / self.scale
            color = CATEGORY_COLORS.get(record.category, "black")
            self.canvas.create_oval(
                cx - MARKER_RADIUS,
                cy - MARKER_RADIUS,
                cx + MARKER_RADIUS,
                cy + MARKER_RADIUS,
                fill=color,
                outline="black",
                tags="marker",
            )
