"""Loads the QIDI decoder modules as package 'qidi', the way Klipper loads them.

tests_support/decoder_package.py explains the package setup. qidi_fields imports its qidi_codes
sibling package-relative, as it must on the printer, so a plain sys.path insert is not enough.
"""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "tests_support"))

# The shared helper lives outside this decoder's dir, so it imports only after the path insert.
from decoder_package import register_decoder_package  # noqa: E402

QIDI_DIR = (
    REPO_ROOT / "rfid-qidi" / "files" / "klipper" / "klippy" / "extras" / "rfid-tags" / "qidi"
)

register_decoder_package("qidi", QIDI_DIR, ("qidi_codes", "qidi_fields"))
