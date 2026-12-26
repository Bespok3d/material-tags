"""Loads the TigerTag decoder modules as package 'tigertag', the way Klipper loads them.

tests_support/decoder_package.py explains the package setup. tigertag_fields imports its
tigertag_names sibling package-relative, so the tests need that package context.
"""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "tests_support"))

# The shared helper lives outside this decoder's dir, so it imports only after the path insert.
from decoder_package import register_decoder_package  # noqa: E402

TIGERTAG_DIR = (
    REPO_ROOT / "rfid-tigertag" / "files" / "klipper" / "klippy" / "extras" / "rfid-tags"
    / "tigertag"
)

register_decoder_package("tigertag", TIGERTAG_DIR, ("tigertag_names", "tigertag_fields"))
