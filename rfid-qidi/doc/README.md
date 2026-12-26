# QIDI Filament Tag decoder

Decodes QIDI filament spool tags on stock firmware and writes the filament into the shared
`rfid_data.json`, so the touchscreen and Spoolman treat a QIDI spool like a Snapmaker one.
Read-only: it never writes a tag.

## No key needed, and none shipped

QIDI leaves its spool tags on the **Mifare factory default key** (`FF FF FF FF FF FF`), the
key every blank Mifare Classic card ships with. There is nothing for you to paste into a
config, nothing for anyone to obtain, and nothing secret in this package. That is the whole
difference from the Bambu and Creality decoders, which do need a key you supply.

The printer's stock reader tries its own Snapmaker key on the card first and fails, which is
normal and harmless: the reader then hands the card to this decoder, which opens it.

## What is on the card, and what is not

The entire QIDI payload is the first data block of sector 1: **three bytes**, then thirteen
zeros.

- **Byte 0:** material code
- **Byte 1:** colour code
- **Byte 2:** manufacturer code (`0x01` is QIDI itself)

So a QIDI tag identifies the filament and nothing else. It carries **no weight, no diameter,
no nozzle or bed temperature, no manufacture date and no SKU**. Those fields are left at their
defaults here rather than invented, and keep coming from your slicer profile or from Spoolman.

A spool whose manufacturer code is not QIDI's own reads as `QIDI-compatible` rather than
`QIDI`, so a third-party spool using the format is still identified and still says so.

## QIDI's own code tables

The material and colour tables are **QIDI's own**, from its published
[QIDI Box RFID tag guide](https://wiki.qidi3d.com/en/QIDIBOX/RFID): every material code from
1 (PLA) to 50 (TPU), PETG Rapido, PAHT-CF and PPS-CF among them, and all 24 colour codes.
The same layout was first read off physical QIDI spools on a U1, and QIDI's guide confirms it.

A spool written in QIDI's format by a community tool (QIDI's guide lists several, for Android,
iPhone, the desktop and the Flipper Zero) reads the same way as a factory spool.

## Unknown codes are reported, never guessed

QIDI's guide leaves some codes blank. A spool that carries one still tracks: the material reads
as `UNKNOWN` with the raw code beside it, the colour is left alone, and the log line says
exactly which code was unmapped:

```text
QIDI: tag read, code not in the tables: material 0x09, colour 0x33
```

If you have a spool that does this, send that line with what the spool actually is.

## Not QIDI? Nothing breaks

A Mifare card that opens on the default key but does not have QIDI's shape (three non-zero
codes, then an all-zero tail) is handed back to the reader untouched, which carries on to the
next decoder and finally to its UID-only fallback. Any card is at worst tracked by its tag UID.

## Status

Stable channel. Version 0.1 was read end to end on a real Snapmaker U1 against physical QIDI
spools (PLA Matte and PETG). Version 0.2.0 reads the same way, with QIDI's full tables: its
decode is unit-tested against those tables and it loads cleanly on a U1, but a physical tag has
not been read with 0.2.0 yet. Requires the RFID Spool Reader,
which is installed automatically.
