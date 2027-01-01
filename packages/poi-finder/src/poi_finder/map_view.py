"""Side map panel: renders biomes.png, markers, and the selected preview."""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from poi_core import PoiRecord
from poi_core.world_map import read_heightmap_size

CANVAS_SIZE = 512
MARKER_RADIUS = 4
SELECTED_MARKER_RADIUS = 6
NORMAL_OUTLINE = "black"
SELECTED_OUTLINE = "yellow"
SELECTED_OUTLINE_WIDTH = 3
LABEL_OFFSET = 6
MIN_RECT_PX = 2
LABEL_FONT = ("TkDefaultFont", 8)
CATEGORY_COLORS = {"prefab": "red", "city": "blue", "spawn": "green"}
MAP_MISSING_MESSAGE = "no map available"
SIZE_MISSING_MESSAGE = "positions cannot be placed"
NO_PREVIEW_MESSAGE = "no preview"
PREVIEW_MAX_SIZE = 256
LEGEND_TEXT = "prefab red, city blue, spawn green; selected: yellow outline"


def map_pixel(
    x: float, z: float, size_x: float, size_z: float, width: int, height: int
) -> tuple[float, float]:
    """Full-image pixel for world (x, z); (0,0) is the image center, +Z (North) is up."""
    px = (x + size_x / 2) / size_x * width
    py = (size_z / 2 - z) / size_z * height
    return (px, py)


class MapPanel(ttk.Frame):
    """Canvas showing biomes.png, markers, and a preview below the map."""

    def __init__(self, parent: tk.Widget):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, width=CANVAS_SIZE, height=CANVAS_SIZE, highlightthickness=0)
        self.canvas.pack()
        self.status = ttk.Label(self, text="")
        self.status.pack()
        ttk.Label(self, text=LEGEND_TEXT).pack()
        self.preview = ttk.Label(self, text=NO_PREVIEW_MESSAGE)
        self.preview.pack()
        self.preview_image = None
        self.image = None
        self.scale = 1
        self.size: tuple[float, float] | None = None

    def set_preview(self, path: Path | None) -> None:
        """Show the preview image at path, or the 'no preview' state on failure."""
        self.preview_image = None
        self.preview.config(image="", text=NO_PREVIEW_MESSAGE)
        if path is None:
            return
        try:
            from PIL import Image, ImageTk
        except ImportError:
            return
        try:
            with Image.open(path) as image:
                image.thumbnail((PREVIEW_MAX_SIZE, PREVIEW_MAX_SIZE))
                photo = ImageTk.PhotoImage(image)
        except (OSError, ValueError, tk.TclError):
            return
        self.preview_image = photo
        self.preview.config(image=photo, text="")

    def set_server(self, server_dir: Path | None) -> None:
        """Load biomes.png and HeightMapSize for one server; show messages on failure."""
        self.canvas.delete("all")
        self.set_preview(None)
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
            from PIL import Image, ImageTk
        except ImportError:
            self._load_map_with_tk(image_path)
            return
        try:
            with Image.open(image_path) as image:
                self.scale = max(1, image.width // CANVAS_SIZE)
                scaled = image.reduce(self.scale) if self.scale > 1 else image.copy()
                self.image = ImageTk.PhotoImage(scaled)
        except (OSError, ValueError, tk.TclError):
            self.status.config(text=MAP_MISSING_MESSAGE)
            return
        self.canvas.create_image(CANVAS_SIZE // 2, CANVAS_SIZE // 2, image=self.image, tags="map")
        self.status.config(text="" if self.size else SIZE_MISSING_MESSAGE)

    def _load_map_with_tk(self, image_path: Path) -> None:
        """Fallback map loader when Pillow is unavailable."""
        try:
            image = tk.PhotoImage(file=str(image_path))
        except tk.TclError:
            self.status.config(text=MAP_MISSING_MESSAGE)
            return
        self.scale = max(1, image.width() // CANVAS_SIZE)
        self.image = image.subsample(self.scale)
        self.canvas.create_image(CANVAS_SIZE // 2, CANVAS_SIZE // 2, image=self.image, tags="map")
        self.status.config(text="" if self.size else SIZE_MISSING_MESSAGE)

    def render(
        self,
        records: list[PoiRecord],
        checked: set[PoiRecord],
        names: dict[PoiRecord, str] | None = None,
        selected: PoiRecord | None = None,
    ) -> None:
        """Full repaint: markers, city border rectangles, and labels for checked/selected POIs."""
        self.canvas.delete("marker")
        if self.image is None or self.size is None:
            return
        width = self.image.width() * self.scale
        height = self.image.height() * self.scale
        offset_x = (CANVAS_SIZE - self.image.width()) / 2
        offset_y = (CANVAS_SIZE - self.image.height()) / 2
        highlighted = {selected} if selected is not None and selected in records else set()

        def canvas_pos(x: float, z: float) -> tuple[float, float]:
            px, py = map_pixel(x, z, self.size[0], self.size[1], width, height)
            return (offset_x + px / self.scale, offset_y + py / self.scale)

        for record in records:
            if record not in checked and record not in highlighted:
                continue
            is_selected = record in highlighted
            outline = SELECTED_OUTLINE if is_selected else NORMAL_OUTLINE
            outline_width = SELECTED_OUTLINE_WIDTH if is_selected else 1
            radius = SELECTED_MARKER_RADIUS if is_selected else MARKER_RADIUS
            cx, cy = canvas_pos(record.x, record.z)
            color = CATEGORY_COLORS.get(record.category, "black")
            if record.corner1 is not None and record.corner2 is not None:
                x1, y1 = canvas_pos(record.corner1[0], record.corner1[2])
                x2, y2 = canvas_pos(record.corner2[0], record.corner2[2])
                left, right = min(x1, x2), max(x1, x2)
                top, bottom = min(y1, y2), max(y1, y2)
                if right - left < MIN_RECT_PX:
                    mid = (left + right) / 2
                    left, right = mid - MIN_RECT_PX / 2, mid + MIN_RECT_PX / 2
                if bottom - top < MIN_RECT_PX:
                    mid = (top + bottom) / 2
                    top, bottom = mid - MIN_RECT_PX / 2, mid + MIN_RECT_PX / 2
                self.canvas.create_rectangle(
                    left,
                    top,
                    right,
                    bottom,
                    outline=outline,
                    width=outline_width,
                    fill="",
                    tags="marker",
                )
            self.canvas.create_oval(
                cx - radius,
                cy - radius,
                cx + radius,
                cy + radius,
                fill=color,
                outline=outline,
                width=outline_width,
                tags="marker",
            )
            label = names.get(record, record.name) if names else record.name
            self.canvas.create_text(
                cx + LABEL_OFFSET,
                cy,
                anchor="w",
                text=label,
                font=LABEL_FONT,
                fill="black",
                tags="marker",
            )
