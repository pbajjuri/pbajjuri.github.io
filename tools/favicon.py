"""Render tools/favicon.svg to every icon file the theme expects, in static/ (which overrides the theme's).

Needs librsvg's `rsvg-convert`. Usage: python3 tools/favicon.py
"""
import pathlib
import struct
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZES = {
    "favicon-16x16.png": 16,
    "favicon-32x32.png": 32,
    "apple-touch-icon.png": 180,
    "android-chrome-192x192.png": 192,
    "android-chrome-512x512.png": 512,
}


def render(size):
    return subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(ROOT / "tools/favicon.svg")],
        check=True, capture_output=True,
    ).stdout


def ico(png, size):
    """Wrap one PNG in an ICO container (6-byte header, 16-byte directory entry, data)."""
    return struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(png), 22) + png


static = ROOT / "static"
static.mkdir(exist_ok=True)
for name, size in SIZES.items():
    (static / name).write_bytes(render(size))
(static / "favicon.ico").write_bytes(ico(render(32), 32))
