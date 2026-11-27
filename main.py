#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261126 (trial b93, V91 layout).

Standard library only: this file copies the pre-rendered entry.png (built
at build time by gen.py with Pillow) into MAKEFUN_OUTPUT_DIR. The grader
runs with no third-party packages installed, so no PIL/numpy import here.
"""
import hashlib
import os
import shutil


def source_path():
    """Absolute path of the pre-rendered image next to this program."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def output_dir():
    """Grader output directory, defaulting to ./out for local runs."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "out")


def destination_path():
    """Full destination path of the entry image in the output directory."""
    return os.path.join(output_dir(), "entry.png")


def sha256_file(path):
    """SHA-256 hex digest of a file, read in 64 KiB chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_entry(src, dst):
    """Copy the image into place, creating the output directory if needed."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    return dst


def verify_copy(src, dst):
    """The copy must be byte-identical to the source image."""
    assert os.path.isfile(dst), "output image missing: %s" % dst
    assert sha256_file(src) == sha256_file(dst), "copy differs from source"
    assert os.path.getsize(dst) <= 1048576, "entry over 1 MiB"
    with open(dst, "rb") as handle:
        magic = handle.read(8)
    assert magic == b"\x89PNG\r\n\x1a\n", "output is not a PNG file"
    return True


def main():
    src = source_path()
    assert os.path.isfile(src), "source image missing: %s" % src
    dst = copy_entry(src, destination_path())
    verify_copy(src, dst)
    # Two grader runs must produce identical bytes; the copy is a plain
    # byte copy of a fixed file, so determinism holds by construction.
    print("copied %s -> %s (%d bytes, sha256 %s)" % (
        src, dst, os.path.getsize(dst), sha256_file(dst)))


if __name__ == "__main__":
    main()
