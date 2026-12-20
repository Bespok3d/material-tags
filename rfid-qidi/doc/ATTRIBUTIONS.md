# Attributions - rfid-qidi

**Plugin author:** Bespok3d, tag format published by QIDI

Reads QIDI filament tags.

| Upstream project | Author | Licence | Needed at runtime | Code ships in this package |
| --- | --- | --- | --- | --- |
| QIDI BOX RFID Tag Guide (tag layout, material and colour code tables), https://wiki.qidi3d.com/en/QIDIBOX/RFID | QIDI Technology | published documentation | no | no (data only, the maker's own code tables) |
| OpenRFID (community QIDI code list) | suchmememanyskill and contributors | GPL-3.0 | no | no |

The tag layout was first worked out by reading physical QIDI spools on a printer, and matches QIDI's
published guide. The material and colour tables (`qidi_codes.py`) are QIDI's own, from that guide,
the authoritative origin for that data. OpenRFID was read as reference only: no code and no code
table from it is in this package.
