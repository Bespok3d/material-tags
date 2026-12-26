# Changelog

## 0.2.0

- TigerTag spools now show their brand and material (for example Polymaker, PLA Silk) instead
  of TigerTag and NONE. The names come from TigerTag's own public-domain tables, which ship
  inside the plugin, so no internet is needed.
- A two-color, three-color or rainbow spool now shows every color its tag holds instead of only
  the first.
- Text only: the description and doc now say testing, the channel this plugin is already on,
  instead of experiment.

## 0.1.0

- First release. Clean-room TigerTag decoder for the open NTAG21x raw-page layout: finds
  the data block by TigerTag's magic header (standard `0x5BF59264` and Plus `0xBC0FCB97`;
  the blank/init marker is declined) and decodes color (RGBA), diameter (from the diameter
  code), nozzle min/max + bed + drying temperatures, weight, and product id (as SKU) into the
  shared `rfid_data.json`. Offsets follow the official TigerTag-RFID-Guide spec (NTAG213,
  big-endian). No key, no reader change - registers as a payload parser on the standard NTAG
  path. Brand and material are kept as numeric ids (their name maps are GPLv3, not vendored).
  Read-only. Experiment channel.
