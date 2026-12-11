from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw


SCRIPT = Path(__file__).parents[1] / "scripts" / "measure_visible_bounds.py"


class MeasureVisibleBoundsTests(unittest.TestCase):
    def run_script(self, image: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(image), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def make_image(
        self, directory: Path, *, transparent_target_background: bool = False
    ) -> Path:
        background = (220, 28, 28, 0) if transparent_target_background else (255, 255, 255, 255)
        image = Image.new("RGBA", (100, 50), background)
        ImageDraw.Draw(image).rectangle((10, 5, 89, 44), fill=(220, 28, 28, 255))
        path = directory / "fixture.png"
        image.save(path)
        return path

    def test_exact_bounds_pass_and_one_pixel_failure(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            image = self.make_image(Path(raw))
            passed = self.run_script(
                image,
                "--target-colour", "#dc1c1c",
                "--distance", "0",
                "--expect-left", "10",
                "--expect-right", "10",
                "--tolerance", "0",
            )
            self.assertEqual(passed.returncode, 0)
            self.assertTrue(json.loads(passed.stdout)["passes"])

            failed = self.run_script(
                image,
                "--target-colour", "#dc1c1c",
                "--distance", "0",
                "--expect-left", "9",
                "--expect-right", "10",
                "--tolerance", "0",
            )
            self.assertEqual(failed.returncode, 1)
            self.assertEqual(json.loads(failed.stdout)["violations"], {"left": 1.0})

    def test_dpr_converts_image_pixels_to_css_pixels(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            image = self.make_image(Path(raw))
            result = self.run_script(
                image,
                "--target-colour", "#dc1c1c",
                "--distance", "0",
                "--dpr", "2",
                "--expect-left", "5",
                "--expect-right", "5",
                "--tolerance", "0",
            )
            data = json.loads(result.stdout)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(data["margins_image_px"]["left"], 10)
            self.assertEqual(data["margins_css_px"]["left"], 5)

    def test_transparent_target_coloured_pixels_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            image = self.make_image(Path(raw), transparent_target_background=True)
            result = self.run_script(
                image,
                "--target-colour", "#dc1c1c",
                "--distance", "0",
                "--expect-left", "10",
                "--expect-right", "10",
                "--tolerance", "0",
            )
            data = json.loads(result.stdout)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(data["margins_image_px"]["left"], 10)

    def test_region_uses_css_coordinates_at_declared_dpr(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            image = self.make_image(Path(raw))
            result = self.run_script(
                image,
                "--region", "0,0,50,25",
                "--dpr", "2",
                "--target-colour", "#dc1c1c",
                "--distance", "0",
            )
            data = json.loads(result.stdout)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(
                data["region_image_px"],
                {"x": 0, "y": 0, "width": 100, "height": 50},
            )

    def test_non_finite_values_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            image = self.make_image(Path(raw))
            for flag in ("--distance", "--dpr", "--expect-left", "--tolerance"):
                result = self.run_script(
                    image,
                    "--target-colour", "#dc1c1c",
                    flag, "nan",
                )
                self.assertNotEqual(result.returncode, 0, flag)
                self.assertEqual(result.stdout, "", flag)


if __name__ == "__main__":
    unittest.main()
