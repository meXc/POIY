"""POI Finder Tkinter application."""

import argparse
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from poi_core.blocks import (
    TARGET_BLOCKS,
    build_block_cache,
    default_prefabs_dir,
    prefab_chances_for_block,
    prefab_stems_for_block,
)
from poi_core.discovery import default_root, scan_servers
from poi_core.index import build_index
from poi_core.localization import default_localization_path, load_localization
from poi_core.previews import resolve_preview
from poi_finder.coordinates import format_coord
from poi_finder.export import write_csv
from poi_finder.filtering import display_name, filter_records
from poi_finder.map_view import MapPanel

CATEGORIES = ("prefab", "city", "spawn")
BLOCK_OPTIONS = TARGET_BLOCKS
BLOCK_FILTER_ALL = "All blocks"
PROMPT_MESSAGE = "Please select 7D2D config data path"
DISABLED_MESSAGE = "no path selected, search by localised named disabled"
CHECKED_GLYPH = "☑"
UNCHECKED_GLYPH = "☐"


def block_option_label(block: str, localization: dict[str, str] | None) -> str:
    """Localized name plus internal block name, or the internal name alone."""
    localized = localization.get(block.lower()) if localization else None
    return f"{localized} ({block})" if localized else block


def resolve_localization_path(default_path, ask_path, notify) -> Path | None:
    """Default file when present; else the user-picked path, None on cancel.

    A picked directory resolves to its Data/Config/Localization.csv when present.
    """
    if default_path and Path(default_path).is_file():
        return Path(default_path)
    chosen = ask_path(PROMPT_MESSAGE)
    if not chosen:
        notify(DISABLED_MESSAGE)
        return None
    path = Path(chosen)
    if path.is_dir():
        candidate = path / "Data" / "Config" / "Localization.csv"
        if candidate.is_file():
            return candidate
    return path


def format_game_coords(x: float, z: float) -> str:
    """In-game compass notation: E/W x - N/S z (x>=0 East, z>=0 North)."""
    ew = "E" if x >= 0 else "W"
    ns = "N" if z >= 0 else "S"
    return f"{ew} {int(abs(x))} - {ns} {int(abs(z))}"


class PoiFinderApp:
    """Main window: server list, search, category filters, results, copy, export."""

    def __init__(
        self,
        tk_root: tk.Tk,
        saves_root: Path | None = None,
        localization_path: Path | None = None,
    ):
        self.tk_root = tk_root
        self.servers: list = []
        self.index = None
        self.filtered: list = []
        self.localization: dict[str, str] | None = None
        self.localization_path: Path | None = None
        self.block_cache: dict[str, list[str]] | None = None
        self.search_var = tk.StringVar()
        self.category_vars = {c: tk.BooleanVar(value=True) for c in CATEGORIES}
        self.block_var = tk.StringVar(value=BLOCK_FILTER_ALL)
        self.only_100_var = tk.BooleanVar(value=False)
        self.checked: set = set()
        self.selected = None

        server_frame = ttk.Frame(tk_root)
        server_frame.pack(side="left", fill="y", padx=8, pady=8)
        ttk.Label(server_frame, text="Servers").pack(anchor="w")
        self.server_list = ttk.Treeview(server_frame, columns=("label",), show="headings")
        self.server_list.heading("label", text="Server")
        self.server_list.column("label", width=260)
        self.server_list.pack(fill="both", expand=True)
        self.server_list.bind("<<TreeviewSelect>>", lambda event: self.on_server_select())

        right = ttk.Frame(tk_root)
        right.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        ttk.Label(right, text="Search POI name").pack(anchor="w")
        ttk.Entry(right, textvariable=self.search_var).pack(fill="x")
        self.search_var.trace_add("write", lambda *_: self.refilter())

        cat_frame = ttk.Frame(right)
        cat_frame.pack(anchor="w", pady=4)
        for category in CATEGORIES:
            ttk.Checkbutton(
                cat_frame,
                text=category,
                variable=self.category_vars[category],
                command=self.refilter,
            ).pack(side="left")

        ttk.Label(cat_frame, text="Block:").pack(side="left", padx=(12, 0))
        self.block_combo = ttk.Combobox(
            cat_frame,
            textvariable=self.block_var,
            state="readonly",
            width=42,
        )
        self.block_combo.pack(side="left")
        ttk.Checkbutton(
            cat_frame,
            text="100% only",
            variable=self.only_100_var,
            command=self.refilter,
        ).pack(side="left", padx=(8, 0))
        self._rebuild_block_options()
        self.block_var.trace_add("write", lambda *_: self.refilter())

        self.count_label = ttk.Label(right, text="No server selected")
        self.count_label.pack(anchor="w")

        panels = ttk.Frame(right)
        panels.pack(fill="both", expand=True)

        columns = ("sel", "name", "category", "chance", "x", "y", "z", "coords")
        self.results = ttk.Treeview(panels, columns=columns, show="headings")
        widths = {
            "sel": 30,
            "name": 170,
            "category": 80,
            "chance": 70,
            "x": 90,
            "y": 70,
            "z": 90,
            "coords": 140,
        }
        for column in columns:
            self.results.heading(column, text="✓" if column == "sel" else column)
            self.results.column(column, width=widths[column], stretch=column != "sel")
        self.results.pack(side="left", fill="both", expand=True)
        self.results.bind("<<TreeviewSelect>>", lambda event: self.on_row_select())
        self.results.bind("<Button-3>", self.on_right_click)
        self.results.bind("<Button-1>", self.on_checkbox_click)
        self.results.bind("<space>", self.toggle_selected)
        self.results.bind("Control-c", lambda event: self.copy_selected())

        self.map_panel = MapPanel(panels)
        self.map_panel.pack(side="left", fill="y")

        button_frame = ttk.Frame(right)
        button_frame.pack(anchor="w", pady=4)
        ttk.Button(button_frame, text="Export CSV", command=self.export_selected).pack(side="left")
        ttk.Button(button_frame, text="Clear map selection", command=self.clear_all_checks).pack(
            side="left"
        )

        self.set_saves_root(saves_root if saves_root is not None else default_root())
        if localization_path is not None:
            self.set_localization(localization_path)

    def set_localization(self, path: Path) -> None:
        """Load Localization.csv; localized search stays off when it is unusable."""
        result = load_localization(path)
        previous_block = self.selected_block()
        self.localization_path = Path(path)
        self.localization = result.mapping if not result.issues and result.mapping else None
        self.block_cache = None
        self._rebuild_block_options(previous_block)
        self.refilter()

    def selected_block(self) -> str | None:
        """Internal block name for the current dropdown selection, or None for unfiltered."""
        label = self.block_var.get()
        return next(
            (
                block
                for block in BLOCK_OPTIONS
                if block_option_label(block, self.localization) == label
            ),
            None,
        )

    def _rebuild_block_options(self, selected: str | None = None) -> None:
        self.block_combo["values"] = [
            BLOCK_FILTER_ALL,
            *(block_option_label(block, self.localization) for block in BLOCK_OPTIONS),
        ]
        self.block_var.set(
            BLOCK_FILTER_ALL
            if selected is None
            else block_option_label(selected, self.localization)
        )

    def active_allowed_prefabs(self) -> set[str] | None:
        """Prefab names for the selected block, limited to 100% matches when requested."""
        chances = self.selected_block_chances()
        if chances is None:
            return None
        if self.only_100_var.get():
            return {name for name, chance in chances.items() if chance >= 100.0 - 1e-9}
        return set(chances)

    def selected_block_chances(self) -> dict[str, float] | None:
        """Lowercased prefab name -> spawn chance percent for the active block filter."""
        block = self.selected_block()
        if block is None:
            return None
        try:
            if self.block_cache is None:
                self.block_cache = build_block_cache(
                    default_prefabs_dir(self.localization_path),
                    localization_path=self.localization_path,
                )
        except OSError:
            self.block_cache = {}
        return prefab_chances_for_block(self.block_cache, block)

    def set_saves_root(self, root_path: Path | None) -> None:
        """Rebuild the server list from a new root (runtime root change)."""
        self.root_path = root_path
        self.servers = scan_servers(root_path) if root_path else []
        self.server_list.delete(*self.server_list.get_children())
        if not self.servers:
            self.count_label.config(text=f"No servers found under {root_path}")
        for server in self.servers:
            self.server_list.insert("", "end", iid=str(server.path), values=(server.display_label,))
        self.index = None
        self.filtered = []
        self.checked.clear()
        self.selected = None
        self.map_panel.set_server(None)
        self._populate_results()

    def on_server_select(self) -> None:
        selected = self.server_list.selection()
        if not selected:
            return
        server = next(s for s in self.servers if str(s.path) == selected[0])
        self.index = build_index(server.path)
        issues = len(self.index.errors)
        suffix = f" ({issues} file issues)" if issues else ""
        self.count_label.config(text=f"{len(self.index.records)} POIs{suffix}")
        self.checked.clear()
        self.selected = None
        self.map_panel.set_server(server.path)
        self.refilter()

    def active_categories(self) -> set[str]:
        return {c for c, var in self.category_vars.items() if var.get()}

    def refilter(self) -> None:
        if self.index is None:
            self.filtered = []
        else:
            self.filtered = filter_records(
                self.index.records,
                self.search_var.get(),
                self.active_categories(),
                self.localization,
                self.active_allowed_prefabs(),
            )
        self.checked.intersection_update(self.filtered)
        self._populate_results()
        self._render_map()

    def chance_label(self, record, chances: dict[str, float] | None) -> str:
        """Display percentage for the active vending filter, blank otherwise."""
        if chances is None or record.category != "prefab":
            return ""
        chance = chances.get(record.name.lower())
        if chance is None:
            return ""
        rounded = round(chance, 2)
        if abs(rounded - round(rounded)) < 1e-9:
            return f"{int(round(rounded))}%"
        return f"{rounded:.2f}".rstrip("0").rstrip(".") + "%"

    def _populate_results(self) -> None:
        self.results.delete(*self.results.get_children())
        chances = self.selected_block_chances()
        for i, record in enumerate(self.filtered):
            self.results.insert(
                "",
                "end",
                iid=str(i),
                values=(
                    CHECKED_GLYPH if record in self.checked else UNCHECKED_GLYPH,
                    display_name(record, self.localization),
                    record.category,
                    self.chance_label(record, chances),
                    record.x,
                    record.y,
                    record.z,
                    format_game_coords(record.x, record.z),
                ),
            )
        self._sync_selection()

    def _sync_selection(self) -> None:
        """Keep the selected record (and its Treeview row) valid after refiltering."""
        if self.selected is not None and self.selected in self.filtered:
            iid = str(self.filtered.index(self.selected))
            self.results.selection_set(iid)
        else:
            self.selected = None

    def on_row_select(self) -> None:
        """Track the selected result row and refresh the map highlight and preview."""
        selection = self.results.selection()
        if selection:
            index = int(selection[0])
            self.selected = self.filtered[index] if index < len(self.filtered) else None
        else:
            self.selected = None
        self._render_map()

    def on_checkbox_click(self, event) -> None:
        """Toggle the box when the click lands on the sel column; rows keep working."""
        column = self.results.identify_column(event.x)
        if column not in ("#sel", "#1"):
            return
        row = self.results.identify_row(event.y)
        if not row:
            return
        self.toggle_check(self.filtered[int(row)])

    def toggle_selected(self, event=None) -> None:
        """Toggle the checkbox of the selected row (space key)."""
        selected = self.results.selection()
        if not selected:
            return
        self.toggle_check(self.filtered[int(selected[0])])

    def toggle_check(self, record) -> None:
        """Add/remove a record from the checked set and refresh table and map."""
        if record in self.checked:
            self.checked.discard(record)
        else:
            self.checked.add(record)
        for i, r in enumerate(self.filtered):
            if r == record:
                self._update_row_checkbox(str(i), record)
        self._render_map()

    def clear_all_checks(self) -> None:
        """Uncheck every row and clear all markers from the map."""
        self.checked.clear()
        for i, r in enumerate(self.filtered):
            self._update_row_checkbox(str(i), r)
        self._render_map()

    def _update_row_checkbox(self, iid: str, record) -> None:
        values = list(self.results.item(iid, "values"))
        values[0] = CHECKED_GLYPH if record in self.checked else UNCHECKED_GLYPH
        self.results.item(iid, values=values)

    def _update_preview(self) -> None:
        path = None
        if self.selected is not None and self.selected.category == "prefab":
            path = resolve_preview(self.selected.name, self.localization_path)
        self.map_panel.set_preview(path)

    def _render_map(self) -> None:
        names = {r: display_name(r, self.localization) for r in self.filtered}
        self.map_panel.render(self.filtered, self.checked, names, selected=self.selected)
        self._update_preview()

    def on_right_click(self, event) -> None:
        row = self.results.identify_row(event.y)
        if row:
            self.results.selection_set(row)
            menu = tk.Menu(self.tk_root, tearoff=0)
            menu.add_command(label="Copy coordinate", command=self.copy_selected)
            menu.post(event.x_root, event.y_root)

    def copy_selected(self) -> str | None:
        selected = self.results.selection()
        if not selected:
            return None
        text = format_coord(self.filtered[int(selected[0])])
        self.tk_root.clipboard_clear()
        self.tk_root.clipboard_append(text)
        return text

    def export_to_path(self, path: Path) -> Path:
        """Write the visible filtered rows; raises ValueError when empty."""
        if not self.filtered:
            raise ValueError("Nothing to export")
        return write_csv(self.filtered, path)

    def export_selected(self) -> Path | None:
        if not self.filtered:
            messagebox.showinfo("Export", "There is nothing to export.")
            return None
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")]
        )
        if not path:
            return None
        return self.export_to_path(Path(path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="poi-finder", description="Look up POIs from 7 Days to Die saves"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help=(
            "saves root (default: first existing Linux snap/XDG/Flatpak "
            "7DaysToDie/SavesLocal, or %%APPDATA%%\\7DaysToDie\\SavesLocal on Windows)"
        ),
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="print discovered servers and exit",
    )
    parser.add_argument(
        "--localization",
        type=Path,
        default=None,
        help=(
            "Localization.csv path (default: Linux snap/XDG/Flatpak Steam game folder, "
            "or ProgramFiles(x86) Steam path on Windows)"
        ),
    )
    args = parser.parse_args(argv)
    root_path = args.root if args.root else default_root()
    servers = scan_servers(root_path) if root_path else []
    if args.list:
        for server in servers:
            print(server.display_label)
        return 0
    if args.localization is not None:
        localization_path = args.localization
    else:
        localization_path = resolve_localization_path(
            default_localization_path(),
            lambda message: filedialog.askopenfilename(
                message=message, filetypes=[("Localization CSV", "*.csv")]
            ),
            lambda message: messagebox.showinfo("Localization", message),
        )
    tk_root = tk.Tk()
    PoiFinderApp(tk_root, root_path, localization_path)
    tk_root.mainloop()
    return 0


if __name__ == "__main__":
    main()
