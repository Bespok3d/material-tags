"""The refresh script renders TigerTag's id tables into an importable, ASCII-only module."""
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

# The script is not a package, so it imports only after the path insert.
from refresh_tigertag_names import render_names_module  # noqa: E402

BRAND_TABLE = [
    {"id": 65535, "name": "Generic", "type_ids": [], "logo_url": ""},
    {"id": 1, "name": "Atome3D", "type_ids": [], "logo_url": ""},
    {"id": 2, "name": "Filamentos España", "type_ids": [], "logo_url": ""},
]
MATERIAL_TABLE = [
    {"id": 55418, "label": "PETG-CF", "material_type": "PETG", "density": 1.3},
    {"id": 10602, "label": "PLA Silk", "material_type": "PLA", "density": 1.24},
]
DATABASE_MANIFEST = {"files": {
    "id_brand.json": {"updatedAt": "2026-12-10T02:15:46Z"},
    "id_material.json": {"updatedAt": "2026-12-05T14:01:52Z"},
}}


def load_rendered(module_text: str) -> dict:
    namespace: dict = {}
    exec(module_text, namespace)  # noqa: S102  The text under test is this script's own output.
    return namespace


def test_renders_brand_and_material_tables():
    namespace = load_rendered(render_names_module(BRAND_TABLE, MATERIAL_TABLE, DATABASE_MANIFEST))
    assert namespace["BRAND_NAMES"] == {1: "Atome3D", 2: "Filamentos España", 65535: "Generic"}
    assert namespace["MATERIAL_NAMES"] == {
        10602: ("PLA", "PLA Silk"), 55418: ("PETG", "PETG-CF"),
    }


def test_rendered_module_is_ascii_and_sorted_by_id():
    module_text = render_names_module(BRAND_TABLE, MATERIAL_TABLE, DATABASE_MANIFEST)
    assert module_text.isascii()
    assert module_text.index("    1: ") < module_text.index("    65535: ")


def test_rendered_module_names_its_upstream_dates():
    module_text = render_names_module(BRAND_TABLE, MATERIAL_TABLE, DATABASE_MANIFEST)
    assert "2026-12-10T02:15:46Z" in module_text
    assert "2026-12-05T14:01:52Z" in module_text


def test_changed_upstream_schema_fails_loudly():
    renamed_field = [{"id": 1, "brand": "Atome3D"}]
    with pytest.raises(KeyError):
        render_names_module(renamed_field, MATERIAL_TABLE, DATABASE_MANIFEST)
    with pytest.raises(ValueError, match="non-text name"):
        render_names_module([{"id": 1, "name": None}], MATERIAL_TABLE, DATABASE_MANIFEST)


@pytest.mark.parametrize("table_name", ["id_brand.json", "id_material.json"])
@pytest.mark.parametrize("forged_time", [
    '2026-12-10T02:15:46Z"""\nimport os\n"""',
    "\u0662\u0660\u0662\u0666-12-10T02:15:46Z",
    None,
])
def test_update_time_that_is_not_a_timestamp_is_refused(table_name, forged_time):
    forged_table_file = {"updatedAt": forged_time}
    forged_manifest = {"files": {**DATABASE_MANIFEST["files"], table_name: forged_table_file}}
    with pytest.raises(ValueError, match="not a timestamp"):
        render_names_module(BRAND_TABLE, MATERIAL_TABLE, forged_manifest)
