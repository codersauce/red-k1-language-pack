import hashlib
from pathlib import Path
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.manifest = self.directory / "red-plugin.toml"
        source = ROOT / "red-plugin.toml"
        self.manifest.write_bytes(source.read_bytes())
        for target in release.TARGETS:
            (self.directory / release.asset(target)).write_bytes(target.encode())

    def test_manifest_pins_each_uploaded_library_and_survives_a_second_release(self):
        tag = release.prepare_release(self.manifest, self.directory)
        contents = self.manifest.read_bytes()
        parsed = tomllib.loads(contents.decode())
        grammar = parsed["languages"]["k1"]["grammar"]
        self.assertEqual(tag, "v" + parsed["plugin"]["version"])
        self.assertNotIn("path", grammar)
        self.assertEqual(set(grammar["targets"]), {
            "aarch64-apple-darwin", "x86_64-apple-darwin",
            "x86_64-unknown-linux-gnu", "x86_64-pc-windows-msvc",
        })
        sums = (self.directory / "SHA256SUMS").read_text().splitlines()
        for target, entry in grammar["targets"].items():
            name = release.asset(target)
            digest = hashlib.sha256(target.encode()).hexdigest()
            self.assertEqual(entry, {
                "url": f"https://github.com/codersauce/red-k1-language-pack/releases/download/{tag}/{name}",
                "sha256": digest,
            })
            self.assertIn(f"{digest}  {name}", sums)
        release.prepare_release(self.manifest, self.directory)
        self.assertEqual(contents, self.manifest.read_bytes())

    def test_incomplete_build_keeps_previous_manifest(self):
        before = self.manifest.read_bytes()
        library = self.directory / release.asset("x86_64-pc-windows-msvc")
        library.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "Missing or invalid library"):
            release.prepare_release(self.manifest, self.directory)
        self.assertEqual(self.manifest.read_bytes(), before)

    def test_unverified_cli_is_never_unpacked(self):
        with (
            patch("platform.machine", return_value="arm64"),
            patch("platform.system", return_value="Darwin"),
            patch("urllib.request.urlopen") as request,
            patch("gzip.decompress") as decompress,
        ):
            request.return_value.__enter__.return_value.read.return_value = b"incorrect digest"
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                release.install_cli("aarch64-apple-darwin")
            decompress.assert_not_called()
