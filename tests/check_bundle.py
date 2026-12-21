"""Verify an offered K1 distribution without executing or installing it."""

import hashlib
import sys
import tarfile
import tempfile
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(archive, asset, target):
    if hashlib.file_digest(archive, "sha256").hexdigest() != asset["sha256"]:
        raise ValueError("K1 archive digest mismatch")
    archive.seek(0)
    with tarfile.open(fileobj=archive, mode="r:gz") as bundle:
        for path in [asset["k1_home"], *asset["required_paths"]]:
            if not bundle.getmember(path).isdir():
                raise ValueError(f"Missing K1 directory {path}")
        server = bundle.getmember(asset["executable"])
        if not server.isfile() or not server.mode & 0o111:
            raise ValueError("Missing executable K1 server")
        with bundle.extractfile(server) as content:
            header = content.read(20)
            if target == "aarch64-apple-darwin" and header[:8] != bytes.fromhex("cffaedfe0c000001"):
                raise ValueError("Expected a Mach-O arm64 binary")
            if target == "x86_64-unknown-linux-gnu" and (
                header[:6] != b"\x7fELF\x02\x01" or header[18:20] != b"\x3e\x00"
            ):
                raise ValueError("Expected an ELF x86-64 binary")
            digest = hashlib.sha256(header)
            for chunk in iter(lambda: content.read(1024 * 1024), b""):
                digest.update(chunk)
            if digest.hexdigest() != asset["executable_sha256"]:
                raise ValueError("K1 server digest mismatch")


def check(target):
    spec = tomllib.loads((ROOT / "red-tools.toml").read_text())["languages"]["k1"]["lsp"]
    if target not in spec["targets"]:
        print(f"Manual setup on {target}. {spec['instructions']}")
        return
    asset = spec["targets"][target]
    with tempfile.TemporaryFile() as archive:
        with urllib.request.urlopen(asset["url"], timeout=90) as response:
            for chunk in iter(lambda: response.read(1024 * 1024), b""):
                if archive.tell() + len(chunk) > 256 * 1024 * 1024:
                    raise ValueError("K1 bundle exceeds Red's download limit")
                archive.write(chunk)
        archive.seek(0)
        verify(archive, asset, target)
    print(f"Verified K1 {spec['version']} for {target}")


if __name__ == "__main__":
    check(sys.argv[1])
