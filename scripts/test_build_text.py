import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from build_text import asset_version, write_generated_text


class BuildTextTests(unittest.TestCase):
    def test_asset_version_is_independent_of_checkout_line_endings(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "site.js"
            lf = "const greeting = 'مرحبا';\nconsole.log(greeting);\n".encode()
            path.write_bytes(lf)
            expected = hashlib.sha256(lf).hexdigest()[:12]
            self.assertEqual(asset_version(path), expected)

            path.write_bytes(lf.replace(b"\n", b"\r\n"))
            self.assertEqual(asset_version(path), expected)

            path.write_bytes(lf.replace(b"console.log", b"console.warn"))
            self.assertNotEqual(asset_version(path), expected)

    def test_generated_text_has_utf8_bytes_with_lf(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "page.html"
            text = "<p>مرحبا</p>\n<p>Dark Echo</p>\n"
            write_generated_text(path, text)
            self.assertEqual(path.read_bytes(), text.encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
