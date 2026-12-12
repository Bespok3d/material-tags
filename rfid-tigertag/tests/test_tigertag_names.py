"""Brand and material names read from a TigerTag's numeric ids through the bundled CC0 tables.

Most tests pin a table entry with monkeypatch, so a refresh of the bundled tables cannot change
their outcome. The last ones check the shipped tables themselves.
"""
import pytest
import tigertag_names
from test_tigertag_fields import TEMPLATE, UID_HEADER, build_block
from tigertag_fields import MAGIC_STANDARD, build_struct, material_sub_type

# The ids build_block writes: id_material at +8, id_brand at +14.
BLOCK_MATERIAL_ID = 0x0042
BLOCK_BRAND_ID = 0x0007
BRAND_ID_SLICE = slice(14, 16)
TIGERTAG_NONE_ID = 65535


def decode_standard_block() -> dict:
    info = build_struct(UID_HEADER + build_block(MAGIC_STANDARD), dict(TEMPLATE))
    assert info is not None
    return info


def test_known_brand_id_names_the_vendor(monkeypatch):
    monkeypatch.setitem(tigertag_names.BRAND_NAMES, BLOCK_BRAND_ID, "Acme Filament")
    info = decode_standard_block()
    assert info["VENDOR"] == "Acme Filament"
    assert info["MANUFACTURER"] == "Acme Filament"


def test_unknown_brand_id_keeps_tigertag(monkeypatch):
    monkeypatch.delitem(tigertag_names.BRAND_NAMES, BLOCK_BRAND_ID, raising=False)
    info = decode_standard_block()
    assert info["VENDOR"] == "TigerTag"
    assert info["MANUFACTURER"] == "TigerTag"


# TigerTag names its no-brand entry Generic; the Spoolman helper treats Generic as untagged.
def test_no_brand_id_keeps_tigertag(monkeypatch):
    monkeypatch.setitem(tigertag_names.BRAND_NAMES, TIGERTAG_NONE_ID, "Generic")
    no_brand_block = bytearray(build_block(MAGIC_STANDARD))
    no_brand_block[BRAND_ID_SLICE] = TIGERTAG_NONE_ID.to_bytes(2, "big")
    info = build_struct(UID_HEADER + bytes(no_brand_block), dict(TEMPLATE))
    assert info is not None
    assert info["VENDOR"] == "TigerTag"
    assert info["MANUFACTURER"] == "TigerTag"


def test_known_material_id_names_type_and_variant(monkeypatch):
    monkeypatch.setitem(tigertag_names.MATERIAL_NAMES, BLOCK_MATERIAL_ID, ("PLA", "PLA Silk"))
    info = decode_standard_block()
    assert info["MAIN_TYPE"] == "PLA"
    assert info["SUB_TYPE"] == "Silk"


def test_plain_material_keeps_the_default_variant(monkeypatch):
    monkeypatch.setitem(tigertag_names.MATERIAL_NAMES, BLOCK_MATERIAL_ID, ("PETG", "PETG"))
    info = decode_standard_block()
    assert info["MAIN_TYPE"] == "PETG"
    assert info["SUB_TYPE"] == "NONE"


def test_material_type_is_upper_case(monkeypatch):
    monkeypatch.setitem(tigertag_names.MATERIAL_NAMES, BLOCK_MATERIAL_ID, ("CoPE", "CoPE"))
    info = decode_standard_block()
    assert info["MAIN_TYPE"] == "COPE"
    assert info["SUB_TYPE"] == TEMPLATE["SUB_TYPE"]


def test_no_material_entry_keeps_the_template(monkeypatch):
    monkeypatch.setitem(tigertag_names.MATERIAL_NAMES, BLOCK_MATERIAL_ID, ("None", "None"))
    info = decode_standard_block()
    assert info["MAIN_TYPE"] == "NONE"
    assert info["SUB_TYPE"] == "NONE"


def test_unknown_material_id_keeps_the_template(monkeypatch):
    monkeypatch.delitem(tigertag_names.MATERIAL_NAMES, BLOCK_MATERIAL_ID, raising=False)
    info = decode_standard_block()
    assert info["MAIN_TYPE"] == "NONE"
    assert info["SUB_TYPE"] == "NONE"


@pytest.mark.parametrize(("material_type", "label", "variant"), [
    ("PLA", "PLA Silk", "Silk"),
    ("PETG", "PETG-CF", "CF"),
    ("PEI", "PEI-9085-CF", "9085-CF"),
    ("PLA", "PLA+", "PLA+"),
    ("PLA", "Biopolymer", "Biopolymer"),
    ("PET", "PETP", "PETP"),
])
def test_material_sub_type_splits_the_label(material_type, label, variant):
    assert material_sub_type(material_type, label) == variant


def test_bundled_tables_hold_tigertags_none_entries():
    assert tigertag_names.BRAND_NAMES[TIGERTAG_NONE_ID] == "Generic"
    assert tigertag_names.MATERIAL_NAMES[TIGERTAG_NONE_ID] == ("None", "None")


def test_bundled_tables_have_no_blank_names():
    material_names = [name for pair in tigertag_names.MATERIAL_NAMES.values() for name in pair]
    assert all(name.strip() for name in tigertag_names.BRAND_NAMES.values())
    assert all(name.strip() for name in material_names)
