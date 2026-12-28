from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import wallpaper as w


class GalleryTests(unittest.TestCase):
    def test_native_matches_original(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ('B.PNG', 'a.jpg', 'a.JPeg', 'x.txt', '.png', '😺.webp', 'ảnh\n123.png'):
                (root / name).touch()
            (root / 'dir.jpg').mkdir()
            (root / 'link.png').symlink_to('a.jpg')
            (root / 'broken.jpg').symlink_to('missing')
            expected = sorted(p for p in root.iterdir()
                              if p.is_file() and p.suffix.lower() in w.SUPPORTED_EXTENSIONS)
            self.assertEqual(w.list_images(root, native=True), expected)

    def test_small_folder_avoids_worker(self):
        from unittest.mock import patch
        with TemporaryDirectory() as folder, patch.dict(w.os.environ, WALLPAPER_RUST="1"):
            root = Path(folder)
            (root / "photo.png").touch()
            with patch("subprocess.check_output", side_effect=AssertionError("unneeded worker")):
                self.assertEqual(w.list_images(root), [root / "photo.png"])

    def test_native_failure_reverts_to_python(self):
        from unittest.mock import patch
        with TemporaryDirectory() as folder, patch.dict(w.os.environ, WALLPAPER_RUST="1"):
            root = Path(folder)
            for i in range(260):
                (root / f"file-{i}.png").touch()
            with patch("subprocess.check_output", side_effect=FileNotFoundError) as worker:
                self.assertEqual(w.list_images(root), w.list_images(root, native=False))
                worker.assert_called_once()

    def test_small_gallery_is_listed_once(self):
        from unittest.mock import patch
        with TemporaryDirectory() as folder, patch.dict(w.os.environ, WALLPAPER_RUST="1"):
            root = Path(folder)
            (root / 'ảnh.PNG').touch()
            (root / 'not-image').touch()
            with patch("os.scandir", wraps=w.os.scandir) as scan:
                self.assertEqual(w.list_images(root), [root / 'ảnh.PNG'])
                self.assertEqual(scan.call_count, 1)
