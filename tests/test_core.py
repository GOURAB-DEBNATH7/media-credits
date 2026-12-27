import tempfile
import unittest
from pathlib import Path

from mediacredits.core import export_credits, validate_manifest


def valid_manifest():
    return {
        "schema_version": 1,
        "assets": [
            {
                "id": "theme-music",
                "path": "assets/theme.mp3",
                "creator": "Example Artist",
                "license": "CC BY 4.0",
                "attribution": "Theme music by Example Artist",
                "source_url": "https://example.org/music",
            }
        ],
    }


class MediaCreditsTests(unittest.TestCase):
    def test_validates_manifest_and_existing_asset(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "assets").mkdir()
            (root / "assets" / "theme.mp3").write_bytes(b"fixture")
            self.assertEqual(validate_manifest(valid_manifest(), root=root, check_files=True), [])

    def test_rejects_duplicate_ids_and_paths_outside_project(self):
        manifest = valid_manifest()
        manifest["assets"].append({**manifest["assets"][0], "path": "../outside.mp3"})
        errors = validate_manifest(manifest)
        self.assertTrue(any("duplicates" in error for error in errors))
        self.assertTrue(any("relative" in error for error in errors))

    def test_rejects_non_http_source_url(self):
        manifest = valid_manifest()
        manifest["assets"][0]["source_url"] = "javascript:alert(1)"
        errors = validate_manifest(manifest)
        self.assertTrue(any("http or https" in error for error in errors))

    def test_exports_attribution_without_markdown_injection(self):
        manifest = valid_manifest()
        manifest["assets"][0]["creator"] = "Artist\n# injected heading"
        output = export_credits(manifest)
        self.assertIn(r"Artist \# injected heading", output)
        self.assertNotIn("\n# injected heading", output)
        self.assertIn(r"CC BY 4\.0", output)


if __name__ == "__main__":
    unittest.main()
