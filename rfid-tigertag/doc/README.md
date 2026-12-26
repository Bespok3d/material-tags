# TigerTag Filament Tag decoder

Decodes TigerTag filament tags on stock firmware and writes the filament into the shared
`rfid_data.json`, so the touchscreen and Spoolman treat a TigerTag spool like a Snapmaker
one. Read-only: it never writes a tag.

## No key needed

TigerTag is an **open** standard on a plain NTAG21x. There is no encryption and no key to
paste - the standard NTAG reader reads it directly, and this decoder finds TigerTag's data
block by its magic header and reads the documented fields.

## What it decodes

- Brand, material type and material variant (see below)
- Color (RGBA), plus color 2 when the aspect says bicolor, or colors 2 and 3 when it says
  tricolor or rainbow
- Filament diameter (from TigerTag's diameter code: 1.75 mm or 2.85 mm)
- Nozzle temperature (min and max)
- Bed temperature
- Drying temperature and time
- Weight (TigerTag's net-quantity field)
- Product id (surfaced as the SKU)

## Brand and material

A TigerTag stores the brand and material as **numeric ids**. TigerTag publishes the tables
that turn those ids into names ("Polymaker", "PLA Silk", ...) under **CC0** (public domain),
and a copy of them ships inside this plugin, so the names show with no internet. The material
shows as its type (PLA) and its variant: the rest of the label after the type (Silk from
"PLA Silk"), or the whole label when it does not start with the type ("PLA+ Silk"). A brand
or material newer than the plugin's copy shows as TigerTag and NONE until the plugin is
updated. A tag with no brand set shows TigerTag.

## Status

Testing channel. Both the standard (`0x5BF59264`) and Plus (`0xBC0FCB97`) magic are
decoded; a blank/init tag is declined. Field offsets follow the official TigerTag-RFID-Guide
spec (NTAG213, pages 0x04-0x27, big-endian). Verified by testers on real tags. Requires the
RFID Spool Reader (installed automatically).
