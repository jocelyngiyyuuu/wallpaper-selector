#!/usr/bin/env python3

from pathlib import Path
import os
import subprocess

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, GdkPixbuf, Gio


WALLPAPER_FOLDER = Path.home() / "Pictures" / "Wallpapers"

SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}


BINARY = Path(__file__).resolve().parent / "rust/target/release/gallery-list"


def _small_gallery(folder):
    entries = []
    with os.scandir(folder) as scan:
        for entry in scan:
            if len(entries) == 255:
                return None
            entries.append(entry)
    images = []
    for entry in entries:
        if Path(entry.name).suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        try:
            if entry.is_file():
                images.append(entry.name)
        except OSError:
            continue
    return [folder / name for name in sorted(images)]


def list_images(folder, *, native=None):
    """Explicit True requires Rust for parity tests. Auto mode can fall back."""
    if native is True or (native is None and os.getenv("WALLPAPER_RUST", "1") == "1"):
        if native is None:
            small = _small_gallery(folder)
            if small is not None:
                return small
        try:
            raw = subprocess.check_output(
                [BINARY, folder, *SUPPORTED_EXTENSIONS], timeout=15, stderr=subprocess.DEVNULL
            )
            return [folder / name for name in raw.decode().split("\0") if name]
        except (OSError, subprocess.SubprocessError, UnicodeError):
            if native is True:
                raise
    return sorted(file for file in folder.iterdir()
                  if file.is_file() and file.suffix.lower() in SUPPORTED_EXTENSIONS)


class WallpaperSelector(Gtk.Application):
    def __init__(self):
        super().__init__(
            application_id="com.khoa.wallpaperselector",
            flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
        )

    def do_activate(self):
        window = Gtk.ApplicationWindow(application=self)
        window.set_title("Wallpaper Selector")
        window.set_default_size(850, 600)

        main_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12,
        )

        main_box.set_margin_top(16)
        main_box.set_margin_bottom(16)
        main_box.set_margin_start(16)
        main_box.set_margin_end(16)

        title = Gtk.Label()
        title.set_markup(
            "<span size='x-large' weight='bold'>Wallpaper Selector</span>"
        )
        title.set_xalign(0)

        subtitle = Gtk.Label(
            label=str(WALLPAPER_FOLDER),
        )
        subtitle.set_xalign(0)
        subtitle.add_css_class("dim-label")

        main_box.append(title)
        main_box.append(subtitle)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)

        self.grid = Gtk.FlowBox()
        self.grid.set_selection_mode(Gtk.SelectionMode.NONE)
        self.grid.set_max_children_per_line(4)
        self.grid.set_min_children_per_line(2)
        self.grid.set_column_spacing(12)
        self.grid.set_row_spacing(12)
        self.grid.set_homogeneous(True)

        scrolled.set_child(self.grid)
        main_box.append(scrolled)

        window.set_child(main_box)

        self.load_wallpapers()

        window.present()

    def load_wallpapers(self):
        WALLPAPER_FOLDER.mkdir(
            parents=True,
            exist_ok=True,
        )

        images = list_images(WALLPAPER_FOLDER)

        if not images:
            label = Gtk.Label(
                label=(
                    "Không tìm thấy ảnh.\n"
                    f"Hãy thêm ảnh vào:\n{WALLPAPER_FOLDER}"
                )
            )

            label.set_margin_top(40)
            self.grid.append(label)
            return

        for image_path in images:
            card = self.create_wallpaper_card(image_path)
            self.grid.append(card)

    def create_wallpaper_card(self, image_path: Path) -> Gtk.Button:
        button = Gtk.Button()
        button.set_tooltip_text(image_path.name)

        card_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=6,
        )

        try:
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                str(image_path),
                220,
                130,
                True,
            )

            picture = Gtk.Picture.new_for_pixbuf(pixbuf)
            picture.set_content_fit(Gtk.ContentFit.COVER)
            picture.set_size_request(220, 130)

            card_box.append(picture)

        except Exception as error:
            error_label = Gtk.Label(
                label="Không đọc được ảnh"
            )

            error_label.set_size_request(220, 130)
            card_box.append(error_label)

            print(f"Lỗi đọc {image_path}: {error}")

        filename = Gtk.Label(
            label=image_path.name
        )

        filename.set_ellipsize(3)
        filename.set_max_width_chars(25)

        card_box.append(filename)

        button.set_child(card_box)

        button.connect(
            "clicked",
            self.set_wallpaper,
            image_path,
        )

        return button

    def set_wallpaper(
        self,
        button: Gtk.Button,
        image_path: Path,
    ):
        uri = image_path.resolve().as_uri()

        commands = [
            [
                "gsettings",
                "set",
                "org.gnome.desktop.background",
                "picture-uri",
                uri,
            ],
            [
                "gsettings",
                "set",
                "org.gnome.desktop.background",
                "picture-uri-dark",
                uri,
            ],
        ]

        try:
            for command in commands:
                subprocess.run(
                    command,
                    check=True,
                )

            print(f"Đã đổi hình nền: {image_path}")

            # Đổi hình nền xong thì tự đóng chương trình
            self.quit()

        except subprocess.CalledProcessError as error:
            print(f"Không thể đổi hình nền: {error}")


if __name__ == "__main__":
    app = WallpaperSelector()
    app.run()
