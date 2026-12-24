"""Creality's unencrypted Type 2 tag (pure, stdlib-only, unit-tested).

Spools Creality handed out at Formnext 2026 carry an Ultralight-type tag instead of the encrypted
Mifare Classic one. Pages 4 to 8 hold the same 40-character record creality_fields decodes, packed
two hex digits to a byte and in the clear, so no key is involved. Layout first published by
DnG-Crafts (K2-RFID issue 62), checked here against four factory spools:

    white, three spools     B2725 1200 00 1 01001 0 FFFFFF 0322 042997 000000
    Starlit Indigo, one     81226 1200 00 1 01001 0 0E4174 0322 071478 000000

Material and color match the labels. The three white spools hold the same record, so [28:34] is not
a serial number of the spool: only the tag UID tells two spools of one kind apart.

The tag has no brand marker. RECORD_PATTERN holds the digits that are the same on every sample and
that no tag of another brand is expected to share: 1200 at [5:9], the pads 1 at [11] and 0 at [17],
and the six closing zeros. The digits that also happened to agree but look like data (batch, length)
are left free.

The chip has 19 pages and answers a read past them with page 0 again, while its capability container
claims 240 bytes. Only pages 0 to 8 are used, so neither matters.
"""
import re

BYTES_PER_PAGE = 4
RECORD_START = 4 * BYTES_PER_PAGE
RECORD_END = 9 * BYTES_PER_PAGE
UID_BYTE_INDEXES = (0, 1, 2, 4, 5, 6, 7)  # byte 3 is a check byte
RECORD_PATTERN = re.compile(
    r"[0-9A-F]{5}1200[0-9A-F]{2}1[0-9A-F]{5}0[0-9A-F]{16}000000")


def record_text(pages: bytes) -> str | None:
    """The tag's record as the text creality_fields decodes, or None if this is not such a tag."""
    record = pages[RECORD_START:RECORD_END].hex().upper()
    return record if RECORD_PATTERN.fullmatch(record) else None


def card_uid(pages: bytes) -> list[int]:
    return [pages[index] for index in UID_BYTE_INDEXES]
