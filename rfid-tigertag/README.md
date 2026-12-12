# rfid-tigertag

Clean-room decoder for **TigerTag** filament tags - an open NTAG21x raw-page block (no key),
anchored on TigerTag's magic header.

- **Status:** testing. No key, no reader change (raw-page payload parser).
- **Decodes:** brand, material type and variant, color (RGBA, plus the second and third colors of a two-color, three-color or
  rainbow spool as RGB), diameter (from the diameter code), nozzle min/max + bed + drying
  temperatures, weight, and the product id (surfaced as SKU).
- **Gotchas:**
  - Both magic variants are handled: standard `0x5BF59264` and Plus `0xBC0FCB97`; the
    blank/init marker `0x6C41A2E1` is declined.
  - **Brand and material** are stored on the tag as numeric ids. The plugin names them from
    TigerTag's own id tables (`id_brand.json`, `id_material.json`), which TigerTag publishes
    under **CC0** (public domain) and which ship inside the plugin as `tigertag_names.py`. An
    id the bundled copy does not know shows the brand as TigerTag and the material as NONE, and
    a tag with no brand set shows TigerTag.
  - **Refreshing the names:** TigerTag adds brands and materials often. Run
    `python3 scripts/refresh_tigertag_names.py` from the repo root, then commit the rewritten
    `tigertag_names.py` with a changelog line. Never edit that file by hand.
  - Offsets follow the official TigerTag-RFID-Guide spec (NTAG213, big-endian).
- Requires the RFID Spool Reader (`rfid-ntag`, auto-installed via `require: rfid-service`).

In-app doc: [doc/README.md](doc/README.md) - Changelog: [doc/CHANGELOG.md](doc/CHANGELOG.md)

## Support this project

Bespok3d is built and maintained in the open, on stock printer firmware. If it saved you an
afternoon, you can [buy me a coffee](https://ko-fi.com/A623L7G).
